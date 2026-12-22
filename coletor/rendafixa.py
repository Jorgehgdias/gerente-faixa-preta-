from base import *
import io, zipfile, pandas as pd
def sgs(c,ini=None,ult=None):
    b=f"https://api.bcb.gov.br/dados/serie/bcdata.sgs.{c}/dados"
    u=f"{b}/ultimos/{ult}?formato=json" if ult else f"{b}?formato=json&dataInicial={ini:%d/%m/%Y}&dataFinal={HOJE:%d/%m/%Y}"
    try: j=pega(u,tent=2,headers={"Cache-Control":"no-cache"}).json()
    except Exception:
        if not ult: time.sleep(5); j=pega(u,tent=4).json()
        else:  # a rota "ultimos" do BC as vezes responde vazio: busca por periodo
            j=pega(f"{b}?formato=json&dataInicial={HOJE-timedelta(45*ult+45):%d/%m/%Y}&dataFinal={HOJE:%d/%m/%Y}").json()[-ult:]
    return [(datetime.strptime(x["data"],"%d/%m/%Y").date(),float(x["valor"])) for x in j]
def acum(s,ini,fim=None):
    p=1
    for d,v in s:
        if d>=ini and (not fim or d<=fim): p*=1+v/100
    return (p-1)*100
COPOM=["2027-01-27","2027-03-17","2027-04-28","2027-06-16","2027-08-04","2027-09-22","2027-10-27","2027-12-08"]
def taxas():
    o={}; a0=date(HOJE.year,1,1); m0=HOJE.replace(day=1); y1=HOJE-timedelta(370)
    for nome,dia,anual in (("cdi",12,4389),("selic",11,1178)):
        s=sgs(dia,y1); an=sgs(anual,ult=1)[0]
        mf=m0-timedelta(1)
        o[nome]=dict(dia=s[-1][1],data=s[-1][0],aa=an[1],mes=acum(s,m0),mesant=acum(s,mf.replace(day=1),mf),ano=acum(s,a0),m12=acum(s,s[-1][0]-timedelta(364)),h=[[d.strftime("%y%m%d"),((1+v/100)**252-1)*100] for d,v in s[::5]])
    meta=[x for x in sgs(432,HOJE-timedelta(365*4)) if x[0]<=HOJE]; o["meta"]=dict(v=meta[-1][1],h=[[d.strftime("%y%m%d"),v] for i,(d,v) in enumerate(meta) if i==0 or v!=meta[i-1][1] or i==len(meta)-1])
    prox=[c for c in COPOM if c>=HOJE.isoformat()]; o["copom"]=dict(prox=prox[0] if prox else None,lista=prox)
    ip=sgs(433,ult=13); o["ipca"]=dict(mes=ip[-1][1],ref=ip[-1][0],m12=sgs(13522,ult=1)[0][1],ano=acum(ip,date(ip[-1][0].year,1,1)),h=[[d.strftime("%y%m%d"),v] for d,v in ip])
    ig=tenta("igpm",lambda:sgs(189,HOJE-timedelta(400))[-12:],[])
    if ig: o["igpm"]=dict(mes=ig[-1][1],ref=ig[-1][0],m12=acum(ig,ig[0][0]))
    po=sgs(195,ult=1)[0]; o["poup"]=dict(mes=po[1],data=po[0])
    pt=sgs(1,date(HOJE.year-1,12,1)); q=lambda d:[v for x,v in pt if x<=d][-1]; u=pt[-1]
    vz=lambda b:(u[1]/b-1)*100
    o["ptax"]=dict(v=u[1],data=u[0],ant=pt[-2][1],dia=vz(pt[-2][1]),mes=vz(q(u[0].replace(day=1)-timedelta(1))),ano=vz(q(date(u[0].year-1,12,31))))
    return o
def focus():
    q="https://olinda.bcb.gov.br/olinda/servico/Expectativas/versao/v1/odata/ExpectativasMercadoAnuais?$top=400&$filter=Indicador%20eq%20'{}'%20and%20baseCalculo%20eq%200&$orderby=Data%20desc&$format=json&$select=Indicador,Data,DataReferencia,Mediana,IndicadorDetalhe"
    o={}
    for k,n in {"ipca":"IPCA","pib":"PIB%20Total","selic":"Selic","cambio":"C%C3%A2mbio"}.items():
        v=[x for x in pega(q.format(n)).json()["value"] if not x["IndicadorDetalhe"]]; ds=v[0]["Data"]; ant=next((x["Data"] for x in v if x["Data"]<=(date.fromisoformat(ds)-timedelta(7)).isoformat()),None)
        o[k]=[dict(ano=a,v=next((x["Mediana"] for x in v if x["Data"]==ds and x["DataReferencia"]==a),None),ant=next((x["Mediana"] for x in v if x["Data"]==ant and x["DataReferencia"]==a),None)) for a in map(str,range(HOJE.year,HOJE.year+3))]; o["data"]=ds
    return o
def tesouro(ipca):
    j=pega("https://www.tesourodireto.com.br/o/rentabilidade/investir").json(); r=pega("https://www.tesourodireto.com.br/o/rentabilidade/resgatar").json()
    res={x["treasuryBondName"]:x for x in r["TesouroLegado"]}; o=[]
    for x in j["TesouroLegado"]:
        n=x["treasuryBondName"]; tx=x["investmentProfitabilityIndexerName"]; num=float(re.search(r"([\d,]+)%",tx)[1].replace(",",".")) if "%" in tx else 0
        v=date.fromisoformat(x["maturityDate"][:10]); an=(v-HOJE).days/365.25
        idx="pre" if "Prefixado" in n else "selic" if "Selic" in n else "ipca"
        base=num if idx=="pre" else ((1+num/100)*(1+ipca/100)-1)*100 if idx=="ipca" else None
        o.append(dict(n=n,tx=tx,num=num,idx=idx,venc=v,pu=x["unitaryInvestmentValue"],min=x["investmentBondMinimumValue"],pur=(res.get(n) or {}).get("unitaryRedemptionValue"),txr=(res.get(n) or {}).get("redemptionProfitabilityFeeIndexerName"),anos=an,semestral="Juros Semestrais" in n,fim=1000*(1+base/100)**an if base else None,ts=x["lastMarketPricingDate"]))
    return o
def tesouro_hist(nomes):
    p=pega("https://www.tesourotransparente.gov.br/ckan/api/3/action/package_show?id=taxas-dos-titulos-ofertados-pelo-tesouro-direto").json()
    u=next(r["url"] for r in p["result"]["resources"] if r["url"].lower().endswith(".csv"))
    d=pd.read_csv(io.BytesIO(pega(u,timeout=180).content),sep=";",decimal=",",encoding="latin1")
    d["dt"]=pd.to_datetime(d["Data Base"],format="%d/%m/%Y"); d=d[d["dt"]>=pd.Timestamp(HOJE-timedelta(366))]; d["venc"]=pd.to_datetime(d["Data Vencimento"],format="%d/%m/%Y").dt.date.astype(str); o={}
    for n,v in nomes:
        tipo=re.sub(r"\s+\d{4}$","",n); x=d[(d["Tipo Titulo"].str.strip()==tipo)&(d["venc"]==v)].sort_values("dt")
        if len(x)>5: o[n]=[[a.strftime("%y%m%d"),float(b)] for a,b in zip(x["dt"],x["Taxa Compra Manha"])][::4]
    return o
def fundos():
    b="https://dados.cvm.gov.br/dados/FI/"
    def inf(a,m):
        z=zipfile.ZipFile(io.BytesIO(pega(f"{b}DOC/INF_DIARIO/DADOS/inf_diario_fi_{a}{m:02d}.zip",timeout=180).content))
        d=pd.concat([pd.read_csv(z.open(n),sep=";",encoding="latin1",dtype={"CNPJ_FUNDO_CLASSE":str,"ID_SUBCLASSE":str},usecols=["CNPJ_FUNDO_CLASSE","ID_SUBCLASSE","DT_COMPTC","VL_QUOTA","VL_PATRIM_LIQ","NR_COTST"]) for n in z.namelist()])
        d["k"]=d["CNPJ_FUNDO_CLASSE"].str.replace(r"\D","",regex=True)+"|"+d["ID_SUBCLASSE"].fillna(""); return d.sort_values("DT_COMPTC")
    mes=lambda d,k:(date(d.year,d.month,1)-timedelta(k*28 if k<2 else k*30)).replace(day=1)
    try: at=inf(HOJE.year,HOJE.month); ref=HOJE.replace(day=1)
    except Exception: ref=(HOJE.replace(day=1)-timedelta(1)).replace(day=1); at=inf(ref.year,ref.month)
    # so datas com informe quase completo
    cont=at.groupby("DT_COMPTC").size(); dt=max(x for x in cont.index if cont[x]>.85*cont.max()); at=at[at["DT_COMPTC"]<=dt]; D=date.fromisoformat(dt)
    pa=(ref-timedelta(1)); an=inf(pa.year,pa.month); l12=D-timedelta(365)
    c12=inf(l12.year,l12.month); dz=c12 if (l12.year,l12.month)==(D.year-1,12) else inf(D.year-1,12)
    u=at.groupby("k").last(); q=lambda d:d.groupby("k")["VL_QUOTA"].last()
    u["mes"]=(u["VL_QUOTA"]/q(an)-1)*100; u["ano"]=(u["VL_QUOTA"]/q(dz)-1)*100; u["m12"]=(u["VL_QUOTA"]/q(c12[c12["DT_COMPTC"]<=l12.isoformat()])-1)*100
    z=zipfile.ZipFile(io.BytesIO(pega(b+"CAD/DADOS/registro_fundo_classe.zip",timeout=180).content))
    c=pd.read_csv(z.open("registro_classe.csv"),sep=";",encoding="latin1",dtype=str); c["c"]=c["CNPJ_Classe"].str.zfill(14); c=c.drop_duplicates("c",keep="last").set_index("c")
    sb=pd.read_csv(z.open("registro_subclasse.csv"),sep=";",encoding="latin1",dtype=str).drop_duplicates("ID_Subclasse").set_index("ID_Subclasse")["Denominacao_Social"]
    u=u[u["DT_COMPTC"]==dt].copy(); u["c"]=u.index.str[:14]; u["sub"]=u.index.str[15:]
    u=u.join(c[["Denominacao_Social","Classificacao","Classificacao_Anbima","Exclusivo","Publico_Alvo"]],on="c")
    u=u[~u["Denominacao_Social"].fillna("").str.contains("MASTER|PRIVATIZA|FMP",case=False)]
    u=u[u["Denominacao_Social"].notna()&(u["Exclusivo"]!="S")&u["mes"].between(-40,40)&u["m12"].between(-70,150)]
    u=u.sort_values("VL_PATRIM_LIQ",ascending=False).drop_duplicates("c")
    prev=u["Denominacao_Social"].str.contains(r"PREV|PGBL|VGBL",case=False); fmt=lambda s:re.sub(r"\s*(DE )?RESPONSABILIDADE LIMITADA|\s*RESP\.?\s*LTDA\.?|\s*-?\s*RESP(ONSABILIDADE)? LIMITADA|FUNDO DE INVESTIMENTO( FINANCEIRO)?( EM COTAS DE FUNDOS DE INVESTIMENTO( FINANCEIRO)?)?|CLASSE DE COTAS|DE CLASSES? DE COTAS","",s,flags=re.I)
    L=lambda x:[dict(n=re.sub(r"\s+"," ",fmt(r.Denominacao_Social)).strip(" -"),cl=r.Classificacao if isinstance(r.Classificacao,str) else "",pl=r.VL_PATRIM_LIQ,cot=int(r.NR_COTST),mes=r.mes,ano=r.ano,m12=r.m12,cnpj=r.c) for r in x.itertuples()]
    v=u[~prev&(u["NR_COTST"]>=1000)]; p=u[prev&(u["VL_PATRIM_LIQ"]>=3e8)]
    return dict(data=dt,maiores=L(v.head(20)),rent=L(v[v["VL_PATRIM_LIQ"]>=1e8].nlargest(20,"m12")),prev=L(p.head(10)),prevrent=L(p.nlargest(10,"m12")))
def contas(cdi):
    fixo=json.loads((RAIZ/"site"/"conteudo"/"contas.json").read_text()); L=[]
    try:
        r=pega("https://www.idinheiro.com.br/investimentos/melhor-cdb-liquidez-diaria-hoje/").text
        for t in re.findall(r"<table.*?</table>",r,re.S):
            if "Rendimento" in t and "Conta<" in t.replace(" ",""):
                import html
                for l in re.findall(r"<tr.*?</tr>",t,re.S)[1:]:
                    c=[re.sub(r"\s+"," ",html.unescape(re.sub(r"<[^>]+>"," ",x))).replace("Ir ao site","").strip() for x in re.findall(r"<td.*?</td>",l,re.S)]
                    m=re.search(r"([\d.,]+)% do CDI",c[1]) if len(c)>2 else None
                    if m: L.append(dict(n=c[0],p=float(m[1].replace(",",".")),c=c[2]))
    except Exception as e: print("contas",e)
    ok=len(L)>=4; L=L if ok else fixo["lista"]
    L=sorted(L,key=lambda x:-x["p"])[:5]
    for x in L: x["aa"]=((1+((1+cdi/100)**(1/252)-1)*x["p"]/100)**252-1)*100
    return dict(lista=L,fonte="iDinheiro",url=fixo["url"],conf=HOJE.isoformat() if ok else fixo["data"])
