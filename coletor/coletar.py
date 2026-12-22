import sys
import warnings; warnings.filterwarnings("ignore")
from base import *
import noticias as N, mercado as M, rendafixa as R, agenda as A, analise as Z, relatorio as B
NC={"PETR":"Petrobras","ITUB":"Itaú","VALE":"Vale","ABEV":"Ambev","BPAC":"BTG Pactual","WEGE":"WEG","BBDC":"Bradesco","ITSA":"Itaúsa","AXIA":"Axia (Eletrobras)","BBAS":"Banco do Brasil","SANB":"Santander","B3SA":"B3","SBSP":"Sabesp","VIVT":"Vivo","SUZB":"Suzano","JBSS":"JBS","RDOR":"Rede D'Or","EMBJ":"Embraer","EMBR":"Embraer","EQTL":"Equatorial","RENT":"Localiza","GGBR":"Gerdau","CPFE":"CPFL","TIMS":"TIM","BBSE":"BB Seguridade","CXSE":"Caixa Seguridade","PRIO":"Prio","RADL":"RD Saúde","ENEV":"Eneva","CMIG":"Cemig","CPLE":"Copel","RAIL":"Rumo","UGPA":"Ultrapar","VBBR":"Vibra","KLBN":"Klabin","PSSA":"Porto","TOTS":"Totvs","MOTV":"Motiva (CCR)","CSAN":"Cosan","LREN":"Renner","ENGI":"Energisa","EGIE":"Engie","ISAE":"ISA Energia","TAEE":"Taesa","CSNA":"CSN","CMIN":"CSN Mineração","BRFS":"BRF","MBRF":"MBRF","NTCO":"Natura","NATU":"Natura","HAPV":"Hapvida","ASAI":"Assaí","MULT":"Multiplan","CYRE":"Cyrela","SMFT":"Smart Fit","GOAU":"Metalúrgica Gerdau","USIM":"Usiminas","BRAP":"Bradespar","NEOE":"Neoenergia","SAPR":"Sanepar","CSMG":"Copasa","MGLU":"Magazine Luiza","STBP":"Santos Brasil","CRFB":"Carrefour Brasil","ALOS":"Allos","POMO":"Marcopolo","IGTI":"Iguatemi","BRAV":"Brava Energia","AURA":"Aura Minerals","DIRR":"Direcional","CURY":"Cury","SLCE":"SLC Agrícola","TOTVS":"Totvs","GRND":"Grendene","WIZC":"Wiz","ODPV":"Odontoprev","FLRY":"Fleury","HYPE":"Hypera","BRSR":"Banrisul","BNBR":"Banco do Nordeste","ABCB":"ABC Brasil","BRBI":"BR Partners","SAUD":"Bradsaúde","CGAS":"Comgás","PASS":"Compass","CEGR":"Naturgy (CEG)"}
SETPT={"Energy Minerals":"Petróleo e gás","Finance":"Financeiro","Consumer Non-Durables":"Alimentos e bebidas","Non-Energy Minerals":"Mineração e siderurgia","Producer Manufacturing":"Bens industriais","Utilities":"Energia e saneamento","Communications":"Telecomunicações","Process Industries":"Papel, química e insumos","Retail Trade":"Varejo","Health Services":"Saúde","Transportation":"Transporte e infraestrutura","Electronic Technology":"Aeroespacial e tecnologia","Technology Services":"Tecnologia","Consumer Services":"Serviços ao consumidor","Health Technology":"Farmacêutico","Distribution Services":"Distribuição","Commercial Services":"Serviços comerciais","Consumer Durables":"Construção e bens duráveis","Industrial Services":"Serviços industriais"}
completo="--completo" in sys.argv or le("acoes").get("dia")!=HOJE.isoformat()
print("completo" if completo else "leve",AGORA)
news=tenta("noticias",N.coleta); 
if not news: news=(le("inv"),le("emp"),le("fin"),le("est").get("uf",{}),le("ia"))
inv,emp,fin,est,ia=news
mk=le("mercado"); p=tenta("painel",M.painel)
if p and p["indices"]:
    for k,L in p.items():  # o que faltar hoje fica com o ultimo valor conhecido
        tem={x["s"] for x in L}; p[k]=L+[x for x in mk.get(k,[]) if x["s"] not in tem and x["dt"]>=(HOJE-timedelta(7)).isoformat()]
    mk.update(p)
c=tenta("cripto",M.cripto) if completo or AGORA.hour%4==0 else None
if c: mk["cripto"]=c
salva("mercado",mk)
rf=le("rf")
if completo or "cdi" not in rf or AGORA.hour in(4,5,6,7,9,10,11,17,18,19,20):
    t=tenta("taxas",R.taxas); rf.update(t or {})
    x=tenta("focus",R.focus); rf["focus"]=x or rf.get("focus")
    x=tenta("tesouro",lambda:R.tesouro(rf["focus"]["ipca"][1]["v"] if rf.get("focus") else 4.5)); rf["tesouro"]=x or rf.get("tesouro",[])
    if completo:
        x=tenta("tesouro hist",lambda:R.tesouro_hist([(y["n"],str(y["venc"])) for y in rf["tesouro"] if "Renda+" not in y["n"] and "Educa+" not in y["n"]])); rf["thist"]=x or rf.get("thist",{})
    if "cdi" in rf: rf["contas"]=tenta("contas",lambda:R.contas(rf["cdi"]["aa"]),rf.get("contas"))
    salva("rf",rf); rf=le("rf")
if completo:
    f=tenta("fundos",R.fundos)
    if f: salva("fundos",f)
ac=le("acoes"); ac.update({k:v for k,v in le("_cache").items() if v})
lb=tenta("lista b3",M.lista_b3) or [dict(s=a["s"],n=a["n"],mc=a["mc"],sub=a.get("sub"),set=a.get("set")) for a in ac.get("br",[])]
q=tenta("cotacoes",lambda:M.cotacoes(lb,["ROXO34.SA","INBR32.SA"]),{})
base=ac.get("fund",{})
if completo:
    for t in [b["s"]+".SA" for b in lb]+M.EUA+M.CHI:
        try: base[t]=M.fund(t)
        except Exception as e: print("  fund",t,str(e)[:80])
        time.sleep(.25)
    ac["fund"]=base
    ac["prox"]=tenta("cvm resultados",lambda:M.cvm_resultados([b["s"] for b in lb]),ac.get("prox",{}))
    prv={}
    for b in lb:
        try: prv[b["s"]]=M.proventos(b["s"]); time.sleep(.6)
        except Exception as e:
            print("  prov",b["s"],str(e)[:100])
            if not prv: break
    print("proventos",len(prv),sum(map(len,prv.values())))
    if prv: ac["prov"]=prv
if q:
    L=[]
    for b in lb:
        r=q.get(b["s"]+".SA")
        if r: L.append({**b,**r,"s":b["s"],"nc":NC.get(b["s"][:4],b["n"].title()[:22].strip(" -")),"set":SETPT.get(b.get("set"),b.get("set") or "Outros")})
    ac["br"]=L
    fx={"USD":1,"HKD":1/7.8,"CNY":1/7.1}
    try: fx["CNY"]=Z.acha(mk["cambio"],"CNYBRL=X")["p"]/Z.acha(mk["cambio"],"BRL=X")["p"]
    except Exception: pass
    for g,T in(("eua",M.EUA),("china",M.CHI)):
        X=[]
        for t in T:
            f=base.get(t)
            if t in q and f and f.get("mc"): X.append({**q[t],"nc":M.NOMES.get(t) or re.sub(r",? (Inc|Corp|Corporation|Company|Holdings|Platforms|Co|Incorporated|plc|\(The\)|Class.*|Common.*)\b\.?.*","",f["nome"] or t).strip(),"mc":f["mc"]*fx.get(f["moeda"],1),"moeda":f["moeda"]})
        ac[g]=sorted(X,key=lambda x:-x["mc"])[:20]
    ac["bancos"]=[dict(x,nc=n) for t,n in(("ITUB4.SA","Itaú"),("BBDC4.SA","Bradesco"),("BBAS3.SA","Banco do Brasil"),("SANB11.SA","Santander"),("BPAC11.SA","BTG Pactual"),("ROXO34.SA","Nubank"),("INBR32.SA","Inter")) if(x:=q.get(t))]
hj=HOJE.isoformat(); div=[]; res=[]
for a in ac.get("br",[]):
    t=a["s"]; f=base.get(t+".SA",{}); pv=(ac.get("prov") or {}).get(t,[])
    d12=[x["v"] for x in pv] if pv else [v for _,v in f.get("div",[])]
    a["d12"]=sum(d12) or None; a["dyc"]=a["d12"]/a["p"]*100 if d12 else None
    fut=[x for x in pv if (x["pg"] or "9")>=hj and x["com"]>=(HOJE-timedelta(200)).isoformat() and (x["pg"] or x["com"]>=hj)]
    for x in fut: div.append(dict(s=t,nc=a["nc"],com=x["com"],pg=x["pg"],v=x["v"],tipo=x["tipo"],y=x["v"]/a["p"]*100))
    if not pv and f.get("ex") and f["ex"]>=hj: div.append(dict(s=t,nc=a["nc"],com=f["ex"],pg=f.get("pg"),v=(f["div"][-1][1] if f.get("div") and f["div"][-1][0]==f["ex"] else None),tipo="Provento",y=None))
    pr=(ac.get("prox") or {}).get(t)
    if f.get("res") or pr: res.append(dict(s=t,nc=a["nc"],d=f.get("res") or pr["est"],est=not f.get("res") or f.get("resest"),per=(pr or {}).get("per"),fonte="Yahoo Finance" if f.get("res") else "Estimativa pela entrega do ano anterior (CVM)"))
ac["agenda"]=dict(div=sorted(div,key=lambda x:x["pg"] or x["com"]),res=sorted(res,key=lambda x:x["d"]))
pm=[]
for a in ac.get("br",[]):
    f=base.get(a["s"]+".SA",{})
    if f.get("alvo") and (f.get("nan") or 0)>=5 and f.get("rec") in("buy","strong_buy"): pm.append(dict(s=a["s"],nc=a["nc"],p=a["p"],alvo=f["alvo"],pot=(f["alvo"]/a["p"]-1)*100,n=f["nan"],rec=f["rec"]))
    for k in("pl","pvp","roe"): a[k]=f.get(k)
ac["promessas"]=sorted(pm,key=lambda x:-x["pot"])[:20]
st={}
for a in ac.get("br",[]):
    if a.get("mes") is not None and a["set"]!="Outros": st.setdefault(a["set"],[]).append(a)
ac["setores"]=sorted([dict(n=k,q=len(v),dia=sum(x["dia"] for x in v)/len(v),mes=sum(x["mes"] or 0 for x in v)/len(v),ano=sum(x["ano"] or 0 for x in v)/len(v)) for k,v in st.items() if len(v)>=2],key=lambda s:-s["mes"])
if completo:
    b3=M.bancos_tri(); ac["tri"]={k:{**b3.get(k,{}), **{x:base.get(t,{}).get(x) for x in("roe","pl","pvp","dy")}} for k,t in {"itau":"ITUB4.SA","bradesco":"BBDC4.SA","bb":"BBAS3.SA","santander":"SANB11.SA","btg":"BPAC11.SA","nubank":"NU","inter":"INTR"}.items()}; ac["dia"]=hj
priv={k:ac.pop(k,None) for k in("fund","prov","prox")}
salva("acoes",ac); (DADOS/"_cache.json").write_text(json.dumps(limpo(priv),separators=(",",":")))
ag=tenta("agenda",A.agenda) or le("agenda").get("l",[])
def ligadas():
    KB=json.loads((RAIZ/"conteudo"/"eventos.json").read_text()); perto=[x for x in ag if (date.fromisoformat(x["d"])-HOJE).days<=8]; ks={}
    for x in perto:
        k=next((e for e in KB if re.search(e["re"],x["t"])),None)
        if k: ks.setdefault(k["n"],k["b"])
    r=N.lote({n:(b,5) for n,b in list(ks.items())[:18]},n=4)
    for x in perto:
        k=next((e for e in KB if re.search(e["re"],x["t"])),None)
        if k and r.get(k["n"]): x["n"]=r[k["n"]]
tenta("noticias dos eventos",ligadas); salva("agenda",{"l":ag})
D={"geral":N.destaques(inv.get("brasil",[]),inv.get("bolsaBR",[]),inv.get("juros",[]),emp.get("brasil",[]),emp.get("globais",[]),fin.get("bancos",[]),*inv.get("bolsas",{}).values(),inv.get("cont",{}).get("namerica",[]),fin.get("pix",[]),fin.get("reforma",[])),
"inv":N.destaques(inv.get("bolsaBR",[]),inv.get("juros",[]),*inv.get("bolsas",{}).values(),inv.get("commodities",[]),n=5),"emp":N.destaques(emp.get("brasil",[]),emp.get("globais",[]),emp.get("cases",[]),emp.get("b2b",[]),n=5,horas=48),"fin":N.destaques(*[fin.get(k,[]) for k in("bancos","global","adquirencia","pix","ceos","agencias")],*[v["n"] for v in fin.get("bancos_",{}).values()],n=6,horas=48)}
g0=le("guia")
if g0.get("dia")!=hj or completo or AGORA.hour<7 or "--guia" in sys.argv:
    g=tenta("guia",lambda:Z.guia(mk,le("rf"),le("rf").get("focus"),ac,ag,D,ac["setores"],ac.get("bancos",[])))
    rl=tenta("relatorio",lambda:B.monta(mk,le("rf"),le("rf").get("focus"),ac,ag,inv,emp,fin,ia,le("fundos")))
    if rl: rl["dia"]=hj; salva("relatorio",rl)
    if g: g["dia"]=hj; salva("guia",g); (RAIZ/"historico").mkdir(exist_ok=True); (RAIZ/"historico"/f"{hj}.json").write_text(json.dumps(limpo(g),ensure_ascii=False,indent=1))
else: g0["dest"]=D; salva("guia",g0)
salva("status",{"falhas":FALHAS})
print("falhas:",FALHAS); print({p.name:p.stat().st_size//1024 for p in DADOS.glob("*.json")})
