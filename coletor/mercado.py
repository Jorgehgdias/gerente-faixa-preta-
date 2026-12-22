from base import *
import yfinance as yf, pandas as pd, io, zipfile
IND={"^BVSP":("Ibovespa","B3 · Brasil","br"),"^GSPC":("S&P 500","Nova York","eua"),"^DJI":("Dow Jones","Nova York","eua"),"^IXIC":("Nasdaq","Nova York","eua"),"^VIX":("VIX (medo)","EUA","eua"),
"^STOXX50E":("Euro Stoxx 50","Zona do Euro","europa"),"^FTSE":("FTSE 100","Londres","europa"),"^GDAXI":("DAX","Frankfurt","europa"),"^FCHI":("CAC 40","Paris","europa"),
"000001.SS":("Xangai Composto","China","china"),"399001.SZ":("Shenzhen","China","china"),"^HSI":("Hang Seng","Hong Kong","china"),"^N225":("Nikkei 225","Tóquio","japao"),"^KS11":("Kospi","Seul","japao"),"^NSEI":("Nifty 50","Índia","japao"),
"^MERV":("Merval","Argentina","latam"),"^MXX":("IPC","México","latam"),"^AXJO":("ASX 200","Austrália","oceania")}
COM={"BZ=F":("Petróleo Brent","US$/barril"),"CL=F":("Petróleo WTI","US$/barril"),"TIO=F":("Minério de ferro","US$/t"),"GC=F":("Ouro","US$/onça"),"SI=F":("Prata","US$/onça"),"HG=F":("Cobre","US$/libra"),"ZS=F":("Soja","US¢/bushel"),"ZC=F":("Milho","US¢/bushel"),"KC=F":("Café arábica","US¢/libra"),"SB=F":("Açúcar","US¢/libra"),"CT=F":("Algodão","US¢/libra"),"CC=F":("Cacau","US$/t"),"LE=F":("Boi gordo (EUA)","US¢/libra"),"NG=F":("Gás natural","US$/MMBtu")}
FX={"BRL=X":("Dólar","R$"),"EURBRL=X":("Euro","R$"),"GBPBRL=X":("Libra","R$"),"CNYBRL=X":("Yuan","R$"),"DX-Y.NYB":("Índice DXY","pontos")}
EUA="NVDA AAPL MSFT GOOGL AMZN META AVGO TSLA BRK-B LLY JPM WMT V ORCL MA XOM NFLX JNJ COST PLTR ABBV BAC AMD HD PG GE".split()
CHI="0700.HK 9988.HK 601398.SS 601288.SS 601939.SS 601988.SS 600519.SS 0941.HK 601857.SS 0883.HK 300750.SZ 1211.HK PDD 3690.HK 1810.HK 2318.HK 600036.SS 601628.SS 9999.HK 688981.SS 1088.HK 600900.SS JD".split()
NOMES={"0700.HK":"Tencent","9988.HK":"Alibaba","601398.SS":"ICBC","601288.SS":"Agricultural Bank","601939.SS":"China Construction Bank","601988.SS":"Bank of China","600519.SS":"Kweichow Moutai","0941.HK":"China Mobile","601857.SS":"PetroChina","0883.HK":"CNOOC","300750.SZ":"CATL","1211.HK":"BYD","PDD":"PDD (Temu)","3690.HK":"Meituan","1810.HK":"Xiaomi","2318.HK":"Ping An","600036.SS":"China Merchants Bank","601628.SS":"China Life","9999.HK":"NetEase","688981.SS":"SMIC","1088.HK":"China Shenhua","600900.SS":"China Yangtze Power","JD":"JD.com"}
FUT={"ES=F":("S&P 500 futuro","pontos"),"NQ=F":("Nasdaq futuro","pontos")}
TNX={"^TNX":("Juro dos EUA em 10 anos","% ao ano")}
def serie(df,t,campo="Close"):
    try: s=df[campo][t].dropna()
    except KeyError: return pd.Series(dtype=float)
    return s
def resumo(df,t,hist=True):
    c=serie(df,t)
    if len(c)<2: return None
    u,a=float(c.iloc[-1]),float(c.iloc[-2]); ult=c.index[-1]
    if ult.date()<HOJE-timedelta(days=12): return None
    def ref(d):
        x=c[c.index.date<=d]; return float(x.iloc[-1]) if len(x) else None
    v=lambda b: (u/b-1)*100 if b else None
    o=serie(df,t,"Open"); hi=serie(df,t,"High"); lo=serie(df,t,"Low")
    r=dict(s=t,p=u,ant=a,dia=v(a),mes=v(ref(ult.date().replace(day=1)-timedelta(1))),ano=v(ref(date(ult.year-1,12,31))),m12=v(ref(ult.date()-timedelta(365))),ab=float(o.iloc[-1]) if len(o) else None,mx=float(hi.iloc[-1]) if len(hi) else None,mn=float(lo.iloc[-1]) if len(lo) else None,dt=ult.date().isoformat())
    if hist:
        h=c[c.index.date>=ult.date()-timedelta(366)]; rec=h.iloc[-30:]; ant=h.iloc[:-30].iloc[::5]
        z=pd.concat([ant,rec]); r["h"]=[[d.strftime("%y%m%d"),float(f"{x:.6g}")] for d,x in z.items()]
    return r
def baixa(ts):
    ts=list(dict.fromkeys(ts)); g=lambda L,t:yf.download(L,period="2y",interval="1d",progress=False,threads=t,auto_adjust=False)
    df=g(ts,4)
    for tent in range(2):  # a origem as vezes falha em alguns codigos: busca de novo so os que faltaram
        falta=[t for t in ts if serie(df,t).empty]
        if not falta: break
        print("  repetindo",falta[:12]); time.sleep(4)
        try:
            d2=g(falta if len(falta)>1 else falta+[next(t for t in ts if t not in falta)],False)
            df=pd.concat([df.drop(columns=[c for c in df.columns if c[1] in falta]),d2[[c for c in d2.columns if c[1] in falta]]],axis=1).sort_index()
        except Exception as e: print("  repeticao",str(e)[:100])
    return df
def painel():
    df=baixa([*IND,*COM,*FX,*FUT,*TNX]); f=lambda M,*n:[dict(resumo(df,t),**dict(zip(n,M[t]))) for t in M if resumo(df,t)]
    return dict(indices=f(IND,"n","l","g"),commodities=f(COM,"n","un"),cambio=f(FX,"n","un"),futuros=f(FUT,"n","un"),juroseua=f(TNX,"n","un"))
def cripto():
    j=pega("https://api.coingecko.com/api/v3/coins/markets?vs_currency=brl&order=market_cap_desc&per_page=20&price_change_percentage=24h,30d,1y").json()
    est={"usdt","usdc","dai","usde","usds","busd","fdusd","steth","wbtc","wsteth","weth","wbeth","usd1","susde","pyusd","weeth","cbbtc"}; o=[]
    for c in [c for c in j if c["symbol"] not in est][:5]:
        time.sleep(7); h=tenta("cripto "+c["id"],lambda:pega(f"https://api.coingecko.com/api/v3/coins/{c['id']}/market_chart?vs_currency=brl&days=365&interval=daily").json()["prices"],[])
        h2=h[:-30][::7]+h[-30:]
        o.append(dict(s=c["symbol"].upper(),n=c["name"],p=c["current_price"],un="R$",dia=c["price_change_percentage_24h_in_currency"],mes=c["price_change_percentage_30d_in_currency"],m12=c["price_change_percentage_1y_in_currency"],mc=c["market_cap"],mx=c["high_24h"],mn=c["low_24h"],h=[[datetime.fromtimestamp(a/1000,TZ).strftime("%y%m%d"),float(f"{b:.6g}")] for a,b in h2]))
    return o
UNIT={"BPAC":"BPAC11","SANB":"SANB11","KLBN":"KLBN11","ENGI":"ENGI11","TAEE":"TAEE11"}
def lista_b3(n=50):
    out=[];pref=set();pg=1
    while pg<8:
        for s in pega(f"https://brapi.dev/api/quote/list?type=stock&sortBy=market_cap_basic&sortOrder=desc&limit=100&page={pg}").json()["stocks"]:
            t=s["stock"]
            if s.get("subType") not in("stock","unit") or t.endswith("F") or not s.get("market_cap"): continue
            out.append(dict(s=t,n=s["name"],mc=s["market_cap"],vol=(s["volume"] or 0)*(s["close"] or 0),sub=s.get("subsector"),set=s.get("sector")))
        pg+=1
        if len({o["s"][:4] for o in out})>n*1.3: break
    m={}
    for o in out:
        k=o["s"][:4]
        if k not in m or o["vol"]>m[k]["vol"]: m[k]=o
    for o in m.values(): o["s"]=UNIT.get(o["s"][:4],o["s"])
    return sorted(m.values(),key=lambda o:-o["mc"])[:n]
def fund(t):
    x=yf.Ticker(t); i=x.info; d=x.dividends
    try: cal=x.calendar or {}
    except Exception: cal={}
    di=lambda v: datetime.fromtimestamp(v,timezone.utc).date().isoformat() if isinstance(v,(int,float)) and v else None
    ed=[e for e in (cal.get("Earnings Date") or []) if e>=HOJE]
    dv=[[k.date().isoformat(),float(v)] for k,v in d.tail(12).items() if k.date()>HOJE-timedelta(400)] if len(d) else []
    return dict(alvo=i.get("targetMeanPrice"),rec=i.get("recommendationKey"),nan=i.get("numberOfAnalystOpinions"),dy=i.get("dividendYield"),dr=i.get("dividendRate"),pl=i.get("trailingPE"),pvp=i.get("priceToBook"),roe=i.get("returnOnEquity"),mc=i.get("marketCap"),moeda=i.get("currency"),nome=i.get("shortName") or i.get("longName"),ex=di(i.get("exDividendDate")),pg=di(i.get("dividendDate")),res=ed[0].isoformat() if ed else None,resest=bool(cal.get("Is Earnings Date Estimate",True)),div=dv,ind=i.get("industry"))
def cotacoes(br,extra):
    ts=[b["s"]+".SA" for b in br]+EUA+CHI+extra; df=baixa(ts); return {t:r for t in ts if (r:=resumo(df,t))}
def cvm_resultados(tickers):
    """data real de entrega da demonstracao anual/trimestral anterior, para estimar a proxima (CVM)"""
    a=HOJE.year; b="https://dados.cvm.gov.br/dados/CIA_ABERTA/DOC/"
    def z(u,n):
        zz=zipfile.ZipFile(io.BytesIO(pega(b+u,timeout=120).content)); return pd.read_csv(zz.open(n),sep=";",encoding="latin1",dtype=str)
    vm=None
    for y in (a,a-1):
        try: vm=z(f"FCA/DADOS/fca_cia_aberta_{y}.zip",f"fca_cia_aberta_valor_mobiliario_{y}.csv"); break
        except Exception as e: print("fca",y,e)
    cn={}
    for _,r in vm.iterrows():
        for t in re.findall(r"[A-Z]{4}\d{1,2}",str(r.get("Codigo_Negociacao"))): cn[t[:4]]=re.sub(r"\D","",r["CNPJ_Companhia"])
    L=[]
    for tipo in("DFP","ITR"):
        for y in (a-1,a):
            try: L.append(z(f"{tipo}/DADOS/{tipo.lower()}_cia_aberta_{y}.zip",f"{tipo.lower()}_cia_aberta_{y}.csv").assign(tipo=tipo))
            except Exception as e: print(tipo,y,str(e)[:80])
    d=pd.concat(L); d["c"]=d["CNPJ_CIA"].str.replace(r"\D","",regex=True); d=d[d["VERSAO"].astype(int)==1]; out={}
    for t in tickers:
        c=cn.get(t[:4]); x=d[d["c"]==c].sort_values("DT_RECEB") if c else d.iloc[:0]
        fut=[(date.fromisoformat(r.DT_RECEB[:10])+timedelta(364),r.tipo,r.DT_REFER) for r in x.itertuples() if isinstance(r.DT_RECEB,str)]
        fut=[f for f in fut if f[0]>=HOJE]
        if fut: f=min(fut); out[t]=dict(est=f[0].isoformat(),per="4T" if f[1]=="DFP" else {"03":"1T","06":"2T","09":"3T"}.get(f[2][5:7],""),ult=x.iloc[-1].DT_RECEB[:10])
    return out
def proventos(t):
    """proventos com data de pagamento (Fundamentus)"""
    r=pega(f"https://www.fundamentus.com.br/proventos.php?papel={t}&tipo=2",tent=1,headers={"User-Agent":"Mozilla/5.0"},timeout=20); r.encoding="latin1"; o=[]
    for l in re.findall(r"<tr[^>]*>(.*?)</tr>",r.text,re.S):
        c=[re.sub(r"<[^>]+>|\s+"," ",x).strip() for x in re.findall(r"<td[^>]*>(.*?)</td>",l,re.S)]
        if len(c)>=4 and re.match(r"\d\d/\d\d/\d{4}",c[0]):
            iso=lambda s: "-".join(reversed(s.split("/"))) if re.match(r"\d\d/\d\d/\d{4}$",s) else None
            f=float(c[4].replace(".","") or 1) if len(c)>4 and c[4] else 1
            o.append(dict(com=iso(c[0]),v=float(c[1].replace(".","").replace(",","."))/f,tipo=c[2].title(),pg=iso(c[3])))
    return [p for p in o if p["com"]>=(HOJE-timedelta(400)).isoformat()]
def bancos_tri():
    o={}
    for k,t in {"itau":"ITUB4.SA","bradesco":"BBDC4.SA","bb":"BBAS3.SA","santander":"SANB11.SA","btg":"BPAC11.SA","nubank":"NU","inter":"INTR"}.items():
        def f():
            q=yf.Ticker(t).quarterly_income_stmt; g=lambda n:[[c.strftime("%Y-%m"),float(v)] for c,v in sorted(q.loc[n].dropna().items())] if n in q.index else []
            return dict(t=t,moeda="US$" if t=="NU" else "R$",lucro=g("Net Income"),receita=g("Total Revenue"))
        o[k]=tenta("tri "+k,f,{})
    return o
