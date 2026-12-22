from base import *
from rendafixa import COPOM
TR={"Core PCE Price Index":"Núcleo do PCE (inflação)","PCE":"PCE (inflação)","CPI":"CPI (inflação ao consumidor)","PPI":"PPI (inflação ao produtor)","GDP Price Index":"Deflator do PIB","GDP":"PIB","Unemployment Claims":"Pedidos de auxílio-desemprego","Unemployment Rate":"Taxa de desemprego","Non-Farm Employment Change":"Payroll (criação de vagas)","ADP Non-Farm Employment Change":"Vagas no setor privado (ADP)","Federal Funds Rate":"Decisão de juros do Fed","FOMC Meeting Minutes":"Ata do Fed","FOMC Statement":"Comunicado do Fed","FOMC Press Conference":"Entrevista do presidente do Fed","Retail Sales":"Vendas no varejo","Consumer Confidence":"Confiança do consumidor","Consumer Sentiment":"Confiança do consumidor (Michigan)","Manufacturing PMI":"PMI industrial","Services PMI":"PMI de serviços","Durable Goods Orders":"Pedidos de bens duráveis","New Home Sales":"Vendas de casas novas","Existing Home Sales":"Vendas de casas usadas","Pending Home Sales":"Vendas pendentes de casas","Main Refinancing Rate":"Decisão de juros do BCE","Monetary Policy Statement":"Comunicado de política monetária","Official Bank Rate":"Decisão de juros (Reino Unido)","Industrial Production":"Produção industrial","Trade Balance":"Balança comercial","Loan Prime Rate":"Taxa de juros de referência","Crude Oil Inventories":"Estoques de petróleo","Natural Gas Storage":"Estoques de gás","JOLTS Job Openings":"Vagas abertas (JOLTS)","Bank Holiday":"Feriado: mercado fechado","Personal Spending":"Gastos pessoais","Personal Income":"Renda pessoal","Richmond Manufacturing Index":"Indústria (Fed de Richmond)","Chicago PMI":"PMI de Chicago","Average Hourly Earnings":"Salário médio por hora","Policy Rate":"Decisão de juros","Building Permits":"Alvarás de construção","Housing Starts":"Início de construções"}
PA={"USD":"EUA","EUR":"Zona do Euro","CNY":"China","GBP":"Reino Unido","JPY":"Japão"}
def agenda():
    o=[]
    def ff():
        for x in pega("https://nfs.faireconomy.media/ff_calendar_thisweek.json").json():
            if x["country"] not in PA or (x["impact"]=="Low" and x["country"]!="USD"): continue
            k=next((k for k in sorted(TR,key=len,reverse=True) if k.lower() in x["title"].lower()),None)
            if x["impact"]=="Low" and k is None: continue
            d=datetime.fromisoformat(x["date"]).astimezone(TZ); fer=x["impact"]=="Holiday"
            suf=" (mês)" if "m/m" in x["title"] else " (12 meses)" if "y/y" in x["title"] else " (trim.)" if "q/q" in x["title"] else ""
            o.append(dict(d=d.date().isoformat() if not fer else x["date"][:10],h=None if fer else d.strftime("%H:%M"),t=(("Prévia: " if "Prelim" in x["title"] or "Flash" in x["title"] else "")+TR[k]+suf) if k else ("Discurso: "+re.sub(r"BOJ Gov","presidente do BC do Japão,",re.sub(r"Fed Chair\w*","presidente do Fed,",re.sub(r"ECB President","presidente do BCE,",re.sub(r"BOE Gov","presidente do BC inglês,",re.sub(r"FOMC Member","dirigente do Fed,",x["title"]))))).replace(" Speaks","") if "Speaks" in x["title"] else x["title"]),p=PA[x["country"]],imp={"High":"alta","Medium":"média"}.get(x["impact"],"baixa"),prev=x["forecast"].replace(".",",") or None,ant=x["previous"].replace(".",",") or None))
    tenta("agenda global",ff)
    def ibge():
        f=HOJE+timedelta(35); pg=1; vis=set()
        r=pega(f"https://servicodados.ibge.gov.br/api/v3/calendario/?qtd=100&de={HOJE:%m-%d-%Y}&ate={f:%m-%d-%Y}").json()
        for x in r["items"]:
            d=datetime.strptime(x["data_divulgacao"][:10],"%d/%m/%Y").date(); t=re.sub(r"\s+"," ",x["titulo"]).strip().replace("Índice Nacional de Preços ao Consumidor Amplo 15","IPCA-15 (prévia da inflação)").replace("Pesquisa Nacional por Amostra de Domicílios Contínua Mensal","Desemprego (PNAD Contínua)").replace("Sistema de Contas Nacionais Trimestrais","PIB do Brasil")
            if t=="Índice Nacional de Preços ao Consumidor Amplo": t="IPCA (inflação oficial)"
            t=t.replace("Índice Nacional de Preços ao Consumidor","INPC") if t=="Índice Nacional de Preços ao Consumidor" else t
            if not HOJE<=d<=f or (d,t) in vis or "Amplo Especial" in t: continue
            vis.add((d,t)); a=re.search(r"IPCA|Desemprego|PIB|Preços ao Consumidor|Contas Nacionais Tri|Domicílios Contínua Mensal|Mensal de Comércio|Mensal de Serviços|Produção Física - Brasil",t)
            o.append(dict(d=d.isoformat(),h="09:00",t=t,p="Brasil",imp="alta" if a else "baixa",prev=None,ant=None,f="IBGE"))
    tenta("agenda ibge",ibge)
    for i in range(35):
        d=HOJE+timedelta(i)
        if d.weekday()==0: o.append(dict(d=d.isoformat(),h="08:25",t="Boletim Focus",p="Brasil",imp="média",prev=None,ant=None,f="Banco Central"))
        if d.isoformat() in COPOM: o.append(dict(d=d.isoformat(),h="18:30",t="Decisão do Copom sobre a Selic",p="Brasil",imp="alta",prev=None,ant=None,f="Banco Central"))
        if d.isoformat() in("2026-12-24","2026-12-25","2027-01-01"): o.append(dict(d=d.isoformat(),h=None,t="Feriado: B3 sem pregão",p="Brasil",imp="média",prev=None,ant=None,f="B3"))
        if d.isoformat()=="2027-03-01": o.append(dict(d=d.isoformat(),h=None,t="Início da cobrança da CBS (reforma tributária)",p="Brasil",imp="alta",prev=None,ant=None))
    vv=set(); o=[x for x in o if x["d"]>=HOJE.isoformat() and not ((k:=(x["d"],x["t"],x["p"])) in vv or vv.add(k))]; o.sort(key=lambda x:(x["d"],x["h"] or "00:00")); return o
