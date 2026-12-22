from base import *
br=lambda v,c=2:"–" if v is None else ("{:,.%df}"%c).format(v).replace(",","X").replace(".",",").replace("X",".")
pc=lambda v,c=2:"–" if v is None else ("+" if v>0 else "")+br(v,c)+"%"
def verbo(v): return "ficou estável" if v is None else "subiu" if v>.05 else "caiu" if v<-.05 else "ficou estável"
def mov(v): return "ficou sem variação informada" if v is None else f"{verbo(v)} {br(abs(v))}%" if abs(v)>.05 else f"ficou estável ({pc(v)})"
def acha(L,s): return next((x for x in L if x["s"]==s),None)
DIAS=["segunda-feira","terça-feira","quarta-feira","quinta-feira","sexta-feira","sábado","domingo"]
def dma(s): d=date.fromisoformat(s[:10]); return f"{d.day:02d}/{d.month:02d}"
def fechado(x):
    """Ultimo pregao COMPLETO, mesmo que o dia de hoje ja esteja aberto."""
    if x and x["dt"]==HOJE.isoformat() and len(x.get("h",[]))>3:
        h=x["h"]; d=h[-2][0]; return dict(x,p=h[-2][1],dia=(h[-2][1]/h[-3][1]-1)*100,dt=f"20{d[:2]}-{d[2:4]}-{d[4:]}")
    return x
def guia(m,rf,fc,ac,ag,dest,setores,bk):
    I=[fechado(x) for x in m["indices"]]; C=[fechado(x) for x in m["commodities"]]; F=[fechado(x) for x in m["cambio"]]
    ib,sp,nq,dj=[acha(I,s) for s in("^BVSP","^GSPC","^IXIC","^DJI")]; us=acha(F,"BRL=X"); eu=acha(F,"EURBRL=X"); pe=acha(C,"BZ=F"); mi=acha(C,"TIO=F"); so=acha(C,"ZS=F"); ou=acha(C,"GC=F"); ca=acha(C,"KC=F")
    if rf and rf.get("ptax",{}).get("dia") is not None and us:
        t=rf["ptax"]; us=dict(us,ptax=1,p=t["v"],dia=t["dia"],mes=t["mes"],ano=t["ano"],dt=t["data"])
    ptax=bool(us and us.get("ptax"))
    P=[]; bk=[fechado(x) for x in bk or []]; top=sorted([fechado(a) for a in ac["br"][:30] if a.get("dia") is not None],key=lambda a:a["dia"])
    if ib:
        t=f"O Ibovespa {mov(ib['dia'])} e fechou em {br(ib['p'],0)} pontos no pregão de {dma(ib['dt'])}. No ano acumula {pc(ib['ano'])}."
        if top: t+=f" Entre as 30 maiores empresas, destaque de alta para {top[-1]['nc']} ({pc(top[-1]['dia'])}) e {top[-2]['nc']} ({pc(top[-2]['dia'])}); na ponta de baixo, {top[0]['nc']} ({pc(top[0]['dia'])}) e {top[1]['nc']} ({pc(top[1]['dia'])})."
        P.append(["Bolsa brasileira",t])
    if sp and nq:
        t=f"Em Nova York, o S&P 500 {mov(sp['dia'])}, o Nasdaq {mov(nq['dia'])}"+(f" e o Dow Jones {mov(dj['dia'])}" if dj else "")+"."
        hs,xg,nk,st=[acha(m["indices"],s) for s in("^HSI","000001.SS","^N225","^STOXX50E")]
        t+=" Na Ásia e na Europa, os números mais recentes: "+", ".join(f"{x['n']} {pc(x['dia'])}" for x in(xg,hs,nk,st) if x)+"."
        P.append(["Bolsas globais",t])
    if us: P.append(["Câmbio",("O dólar PTAX, taxa oficial do Banco Central, " if ptax else "O dólar ")+f"{mov(us['dia'])} em {dma(us['dt'])}, a R$ {br(us['p'],4)}"+(f", e o euro está em R$ {br(eu['p'],3)}" if eu else "")+f". No mês, o dólar acumula {pc(us['mes'])}; no ano, {pc(us['ano'])}."])
    cs=[x for x in(pe,mi,so,ca,ou) if x]
    if cs:
        g=max(cs,key=lambda x:abs(x["dia"])); P.append(["Commodities","; ".join(f"{x['n']} {pc(x['dia'])} ({x['un'].split('/')[0]} {br(x['p'])})" for x in cs)+f". O movimento mais forte foi o de {g['n'].lower()}."])
    if rf:
        dd=(date.fromisoformat(rf["copom"]["prox"])-HOJE).days if rf["copom"]["prox"] else None
        t=f"A meta da Selic está em {br(rf['meta']['v'])}% ao ano e o CDI em {br(rf['cdi']['aa'])}%. O CDI rende {br(rf['cdi']['mes'])}% no mês e {br(rf['cdi']['ano'])}% no ano até aqui. O IPCA de 12 meses é de {br(rf['ipca']['m12'])}%, o que deixa um juro real perto de {br(((1+rf['cdi']['aa']/100)/(1+rf['ipca']['m12']/100)-1)*100,1)}% ao ano."
        if dd is not None: t+=f" A próxima decisão do Copom sai em {dma(rf['copom']['prox'])}/{rf['copom']['prox'][:4]}, daqui a {dd} dias."
        P.append(["Juros e inflação",t])
    if fc:
        a,b=fc["selic"][0],fc["selic"][1]; i0,i1=fc["ipca"][0],fc["ipca"][1]; seta=lambda x:"" if x["ant"] is None or abs(x["v"]-x["ant"])<.005 else f" (era {br(x['ant'])}% há uma semana)"
        P.append(["O que o mercado projeta",f"No Focus de {dma(fc['data'])}, a mediana para o IPCA é {br(i0['v'])}% em {i0['ano']}{seta(i0)} e {br(i1['v'])}% em {i1['ano']}{seta(i1)}. Para a Selic, {br(b['v'])}% no fim de {b['ano']}. Para o PIB de {fc['pib'][1]['ano']}, {br(fc['pib'][1]['v'])}%."])
    # ganchos: regra -> assunto que o gerente leva para a conversa
    G=[]
    def g(ti,fato,quem,per,sol): G.append(dict(t=ti,fato=fato,quem=quem,p=per,sol=sol))
    if us and abs(us["dia"])>=.4:
        s=us["dia"]>0; g("Dólar "+("em alta" if s else "em queda"),f"O dólar {mov(us['dia'])}, a R$ {br(us['p'],3)}.","Importadores, indústrias com insumo dolarizado e viajantes" if s else "Exportadores e agronegócio","Quanto do seu custo hoje está em dólar, e o que acontece com a sua margem se ele subir mais 5%?" if s else "Com o dólar neste preço, a sua margem na exportação ainda fecha? Você trava alguma parte?","Câmbio pronto, trava (NDF), ACC/ACE e carta de crédito")
    if pe and abs(pe["dia"])>=1.5: g("Petróleo "+("em alta" if pe["dia"]>0 else "em queda"),f"O Brent {mov(pe['dia'])}, a US$ {br(pe['p'])}.","Transportadoras, postos, distribuidoras e indústrias de plástico","O combustível pesa quanto no seu custo, e o seu contrato de frete repassa esse aumento?","Capital de giro sazonal, cartão frota e antecipação de recebíveis")
    for x,q in((so,"Produtores, revendas de insumos e cooperativas"),(ca,"Cafeicultores, torrefadoras e exportadores"),(mi,"Mineração, siderurgia e fornecedores da cadeia")):
        if x and abs(x["dia"])>=1.5: g(f"{x['n']} "+("em alta" if x["dia"]>0 else "em queda"),f"{x['n']} {mov(x['dia'])}.",q,"Você já fixou preço de parte da produção ou está exposto ao mercado?","Custeio, CPR, trava de preço e seguro")
    if rf:
        j=rf["cdi"]["aa"]; g("Juro alto muda a conversa do caixa",f"O CDI está em {br(j)}% ao ano: R$ 100 mil parados deixam de render perto de R$ {br(100000*((1+j/100)**(1/12)-1),0)} brutos por mês.","Empresas com sobra de caixa e clientes PF com saldo em conta","Quanto do seu caixa fica parado entre receber do cliente e pagar o fornecedor?","CDB de liquidez diária, aplicação automática e gestão de caixa")
    fimano=date(2026,12,31)
    if HOJE<=fimano: g("LCI e LCA: últimos dias de isenção",f"Papéis emitidos e pagos até 31/12/2026 seguem isentos de IR até o vencimento. Os emitidos a partir de 01/01/2027 pagam 5% sobre o rendimento.","Clientes PF com CDB vencendo ou dinheiro em conta","Você tem algum recurso que pode ficar aplicado e ainda aproveitar a isenção deste ano?","LCI e LCA dentro do perfil e do prazo do cliente")
    elif HOJE<=date(2027,3,31): g("LCI e LCA agora pagam 5%","As emissões feitas desde 01/01/2027 têm 5% de IR sobre o rendimento. As anteriores seguem isentas até o vencimento.","Clientes PF que comparam LCI com CDB","Você já comparou o rendimento líquido da LCI nova com o do CDB no mesmo prazo?","Comparação líquida entre LCI, LCA, CDB e Tesouro")
    dv=[a for a in ac["agenda"]["div"] if a.get("pg")==HOJE.isoformat() or a["com"]==HOJE.isoformat()]
    if dv: g("Dividendos no radar",", ".join(sorted({f"{a['s']}" for a in dv})[:6])+" tem data-com ou pagamento hoje.","Investidores PF e holdings familiares","O que você faz com o dividendo que cai na conta: reinveste ou deixa parado?","Reinvestimento, previdência e carteira de renda")
    g("Reforma tributária","Por acordo homologado no STF em 21/12/2026, a cobrança da CBS passou para 1º de março de 2027.","Toda empresa, com atenção a serviços e a quem vende para outras empresas","O seu contador já simulou o efeito do novo imposto no seu preço e no seu capital de giro?","Capital de giro, conta de recebimento integrada e antecipação")
    pg=[x for x in ag if x["d"]==HOJE.isoformat()]
    M=[]
    if bk:
        b=sorted(bk,key=lambda x:-x["dia"]); M.append(["Bancos na bolsa",", ".join(f"{x['nc']} {pc(x['dia'])}" for x in b)+f". No mês, o melhor desempenho é de {max(bk,key=lambda x:x['mes'] or -99)['nc']} ({pc(max(bk,key=lambda x:x['mes'] or -99)['mes'])})."])
    E=[]
    if setores:
        z=sorted(setores,key=lambda s:-s["mes"]); f=lambda L:", ".join(f"{s['n']} ({pc(s['mes'],1)})" for s in L)
        E.append(["Setores na bolsa neste mês",f"Melhor desempenho: {f(z[:3])}. Pior desempenho: {f(z[::-1][:3])}. A conta é a média das 50 maiores empresas da B3 em cada setor."])
    ref=ib["dt"] if ib else HOJE.isoformat()
    abre=f"{DIAS[HOJE.weekday()].capitalize()}, {HOJE.day:02d}/{HOJE.month:02d}. "
    if ib and us and sp:
        hum="positivo" if ib["dia"]>.3 else "negativo" if ib["dia"]<-.3 else "sem direção clara"; abre+=f"O último pregão foi {hum} no Brasil ({pc(ib['dia'])}), com dólar a R$ {br(us['p'],2)} e S&P 500 em {pc(sp['dia'])}. "
    alta=[x for x in pg if x["imp"]=="alta"]; abre+=(f"Hoje, o ponto de atenção é {alta[0]['t']}"+(f", às {alta[0]['h']}" if alta[0].get("h") else "")+"." if alta else f"A agenda de hoje tem {len(pg)} evento{'s' if len(pg)!=1 else ''} no radar." if pg else "A agenda de hoje está leve: bom dia para carteira e prospecção.")
    return dict(abre=abre,ref=ref,inv=P,fin=M,emp=E,ganchos=sorted(G,key=lambda x:0 if "isenção" in x["t"] else 1)[:7],dest=dest)
