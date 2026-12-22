"""Bom dia, mercado: relatorio completo da manha, montado a partir dos dados e manchetes coletados."""
from base import *
from analise import br,pc,mov,verbo,acha,fechado,dma,DIAS
import noticias as N
MES="janeiro fevereiro março abril maio junho julho agosto setembro outubro novembro dezembro".split()
def lista(L): L=[x for x in L if x]; return L[0] if len(L)==1 else ", ".join(L[:-1])+" e "+L[-1] if L else ""
def quando(d):
    n=(date.fromisoformat(d)-HOJE).days; return "hoje" if n==0 else "amanhã" if n==1 else f"{DIAS[date.fromisoformat(d).weekday()]}, {dma(d)}"
def top(*g,n=4,h=36):
    fim=HOJE.weekday() in(5,6,0); return N.destaques(*[x or [] for x in g],n=n,horas=72 if fim else h)
def monta(m,rf,fc,ac,ag,inv,emp,fin,ia,fundos):
    I=m["indices"]; C=[fechado(x) for x in m["commodities"]]; F=[fechado(x) for x in m["cambio"]]; fut=m.get("futuros",[])
    ib,sp,nq,dj,vx=[fechado(acha(I,s)) for s in("^BVSP","^GSPC","^IXIC","^DJI","^VIX")]
    us,eu,dx=[acha(F,s) for s in("BRL=X","EURBRL=X","DX-Y.NYB")]; pt=(rf or {}).get("ptax",{}); pe,mi,so,mo,ca,bo,ou=[acha(C,s) for s in("BZ=F","TIO=F","ZS=F","ZC=F","KC=F","LE=F","GC=F")]
    t10=fechado(acha(m.get("juroseua",[]),"^TNX")); S=[]; R=[]
    def sec(k,t,p,news=None,tab=None,ir=None): 
        p=[x for x in p if x]
        if p or news or tab: S.append(dict(k=k,t=t,p=p,n=news or [],tab=tab or [],ir=ir))
    hojeag=[x for x in ag if x["d"]==HOJE.isoformat()]; prox=[x for x in ag if x["d"]>HOJE.isoformat() and (date.fromisoformat(x["d"])-HOJE).days<=7]
    B=[fechado(a) for a in ac["br"][:50] if a.get("dia") is not None]; B30=sorted(B[:30],key=lambda a:a["dia"])
    hojeag=hojeag; al=[x for x in hojeag+prox if x["imp"]=="alta"]; real=None; inn=[]
    # ---- 1. mundo
    try:
        asia=[acha(I,s) for s in("^N225","000001.SS","^HSI","^KS11")]; eur=[acha(I,s) for s in("^STOXX50E","^GDAXI","^FTSE","^FCHI")]
        p=[]
        if sp:
            x=f"Nova York encerrou o pregão de {dma(sp['dt'])} com o S&P 500 em {pc(sp['dia'])}, aos {br(sp['p'],0)} pontos"+(f", e o Nasdaq em {pc(nq['dia'])}" if nq else "")+(f". O Dow Jones variou {pc(dj['dia'])}" if dj else "")+f". No ano, o S&P 500 acumula {pc(sp['ano'])}."
            if vx: x+=f" O VIX, conhecido como índice do medo, está em {br(vx['p'],1)}: "+("sinal de mercado tranquilo." if vx["p"]<16 else "nível de atenção moderada." if vx["p"]<24 else "nível que mostra nervosismo.")
            p.append(x)
        if t10: p.append(f"O juro do título americano de dez anos, referência para o custo do dinheiro no mundo, está em {br(t10['p'])}% ao ano, contra {br(t10['ant'])}% na leitura anterior."if t10.get("ant") else "")
        if fut: p.append("Nos contratos futuros, que indicam a direção da abertura, "+lista([f"{x['n']} varia {pc(x['dia'])}" for x in fut])+".")
        A=[x for x in asia if x]; hj=[x for x in A if x["dt"]==HOJE.isoformat()]
        if A: p.append(("Na Ásia, os pregões de hoje mostram " if hj else "Na Ásia, o último pregão mostrou ")+lista([f"{x['n']} em {pc(x['dia'])}" for x in (hj or A)])+"." + (" "+("Na Europa, os negócios de hoje têm " if eur[0] and eur[0]["dt"]==HOJE.isoformat() else "Na Europa, o último fechamento teve ")+lista([f"{x['n']} em {pc(x['dia'])}" for x in eur if x])+"." if any(eur) else ""))
        cont=inv.get("cont",{}); sec("mundo","Como o mundo amanhece",p,top(cont.get("namerica"),cont.get("europa"),cont.get("asia"),*inv.get("bolsas",{}).values(),n=5),ir="inv/bolsas")
    except Exception as e: print("  parte mundo:",type(e).__name__,str(e)[:120]); FALHAS.append("relatorio: mundo")
    # ---- 2. brasil bolsa
    try:
        p=[]
        if ib:
            x=f"O Ibovespa {mov(ib['dia'])} no pregão de {dma(ib['dt'])} e fechou em {br(ib['p'],0)} pontos."
            l=acha(I,"^BVSP")
            if l is ib or l["dt"]==ib["dt"]: x+=f" Abriu em {br(l['ab'],0)}, foi à máxima de {br(l['mx'],0)} e à mínima de {br(l['mn'],0)}." if l.get("ab") and l.get("mx") and l.get("mn") else ""
            x+=f" No mês, acumula {pc(ib['mes'])}; no ano, {pc(ib['ano'])}; em 12 meses, {pc(ib['m12'])}."
            p.append(x)
        if B30:
            al=[a for a in B30[::-1] if a["dia"]>0][:3]; qd=[a for a in B30 if a["dia"]<0][:3]; f=lambda L:lista([f"{a['nc']} ({pc(a['dia'])})" for a in L]); sobe=sum(a["dia"]>0 for a in B)
            p.append(f"Das {len(B)} maiores empresas, {sobe} subiram. Entre as 30 maiores, "+(f"as altas mais fortes foram de {f(al)}" if al else "não houve altas")+(f", e as quedas mais fortes, de {f(qd)}." if qd else "."))
        st=ac.get("setores") or []
        if len(st)>5: p.append(f"Por setor, no mês, o melhor desempenho médio é de {st[0]['n'].lower()} ({pc(st[0]['mes'],1)}) e o pior, de {st[-1]['n'].lower()} ({pc(st[-1]['mes'],1)}).")
        sec("bolsa","Bolsa brasileira",p,top(inv.get("bolsaBR"),inv.get("dividendos"),n=4),ir="inv/br20")
    except Exception as e: print("  parte brasil bolsa:",type(e).__name__,str(e)[:120]); FALHAS.append("relatorio: brasil bolsa")
    # ---- 3. cambio
    try:
        p=[]
        if pt.get("dia") is not None: p.append(f"A PTAX, taxa oficial do Banco Central, {verbo(pt['dia'])} {br(abs(pt['dia']))}% em {dma(pt['data'])}, a R$ {br(pt['v'],4)}. No mês, a variação é de {pc(pt['mes'])}; no ano, {pc(pt['ano'])}.")
        elif us: p.append(f"O dólar {mov(us['dia'])}, a R$ {br(us['p'],3)}.")
        if eu: p.append(f"O euro está em R$ {br(eu['p'],3)}"+(f" e o índice DXY, que mede o dólar contra moedas fortes, em {br(dx['p'],2)} pontos ({pc(dx['dia'])})" if dx else "")+".")
        if fc and fc["cambio"][1]["v"]: p.append(f"O mercado projeta dólar a R$ {br(fc['cambio'][1]['v'])} no fim de {fc['cambio'][1]['ano']}, segundo o Focus.")
        sec("cambio","Câmbio",p,ir="inv/cambio")
    except Exception as e: print("  parte cambio:",type(e).__name__,str(e)[:120]); FALHAS.append("relatorio: cambio")
    # ---- 4. juros
    try:
        p=[]
        if rf:
            real=((1+rf["cdi"]["aa"]/100)/(1+rf["ipca"]["m12"]/100)-1)*100; dd=(date.fromisoformat(rf["copom"]["prox"])-HOJE).days if rf["copom"]["prox"] else None
            p.append(f"A Selic está em {br(rf['meta']['v'])}% ao ano e o CDI em {br(rf['cdi']['aa'])}%. O CDI rendeu {br(rf['cdi']['mes'])}% no mês até {dma(rf['cdi']['data'])} e {br(rf['cdi']['ano'])}% no ano."+(f" A próxima decisão do Copom é em {dma(rf['copom']['prox'])}, daqui a {dd} dias." if dd else " O Copom decide hoje, após as 18h30." if dd==0 else ""))
            p.append(f"O IPCA de 12 meses está em {br(rf['ipca']['m12'])}%. Descontada a inflação, o CDI paga juro real próximo de {br(real,1)}% ao ano. A poupança rende {br(rf['poup']['mes'])}% ao mês.")
            def ant(n):
                h=rf.get("thist",{}).get(n) or []; lim=(HOJE-timedelta(30)).strftime("%y%m%d"); v=[b for a,b in h if a<=lim]; return v[-1] if v else None
            T=[t for t in rf.get("tesouro",[]) if t["idx"] in("pre","ipca") and "Renda+" not in t["n"] and "Educa+" not in t["n"] and not t["semestral"]]; o=[]
            for t in ([t for t in T if t["idx"]=="pre"][:2]+[t for t in T if t["idx"]=="ipca"][:2]):
                a=ant(t["n"]); o.append(f"{t['n'].replace('Tesouro ','')} paga {t['tx']}"+(f" (um mês antes, {br(a)}%)" if a else ""))
            if o: p.append("No Tesouro Direto, "+"; ".join(o)+". Taxa que sobe derruba o preço de quem precisa vender antes do vencimento; taxa que cai valoriza.")
        if fc:
            i=[x for x in fc["ipca"] if x["v"] is not None]; dif=[f"{x['ano']} ({br(x['ant'])}% para {br(x['v'])}%)" for x in i if x["ant"] is not None and abs(x["v"]-x["ant"])>=.005]
            p.append(f"No Focus de {dma(fc['data'])}, a mediana do IPCA é "+lista([f"{br(x['v'])}% em {x['ano']}" for x in i[:2]])+(". Mudaram na semana as projeções de "+lista(dif) if dif else ". As projeções de inflação não mudaram na semana")+f". Para o fim de {fc['selic'][1]['ano']}, a Selic esperada é {br(fc['selic'][1]['v'])}% e o crescimento do PIB, {br(fc['pib'][1]['v'])}%.")
        sec("juros","Juros, inflação e renda fixa",p,top(inv.get("juros"),inv.get("rendafixa"),inv.get("economistas"),n=5,h=60),ir="inv/rf")
    except Exception as e: print("  parte juros:",type(e).__name__,str(e)[:120]); FALHAS.append("relatorio: juros")
    # ---- 5. commodities e cripto
    try:
        p=[]
        en=[x for x in(pe,acha(C,"NG=F")) if x]; me=[x for x in(mi,ou,acha(C,"HG=F")) if x]; agr=[x for x in(so,mo,ca,bo,acha(C,"SB=F")) if x]; f=lambda L:lista([f"{x['n'][0].lower()+x['n'][1:]} {pc(x['dia'])}" for x in L])
        if pe: p.append(f"Energia: {f(en)}. O barril do Brent está em US$ {br(pe['p'])}, com {pc(pe['mes'])} no mês.")
        if me: p.append(f"Metais: {f(me)}.")
        if agr: p.append(f"Campo: {f(agr)}.")
        cr=m.get("cripto") or []
        if cr: p.append("Criptomoedas em 24 horas: "+lista([f"{x['n']} {pc(x['dia'])}" for x in cr[:3] if x.get("dia") is not None])+f". O bitcoin vale cerca de R$ {br(cr[0]['p']/1000,0)} mil.")
        sec("commodities","Commodities e criptomoedas",p,top(inv.get("commodities"),inv.get("cripto"),n=3),ir="inv/commodities")
    except Exception as e: print("  parte commodities e cripto:",type(e).__name__,str(e)[:120]); FALHAS.append("relatorio: commodities e cripto")
    # ---- 6. economia
    try:
        sec("economia","Economia no Brasil e no mundo",["No Brasil, estas foram as notícias que mais apareceram desde ontem. Em seguida, as dos demais continentes."],top(inv.get("brasil"),fin.get("reforma"),emp.get("altaqueda"),n=5)+top(cont.get("lamerica"),cont.get("africa"),cont.get("oceania"),n=3,h=72),ir="inv/mundo")
    except Exception as e: print("  parte economia:",type(e).__name__,str(e)[:120]); FALHAS.append("relatorio: economia")
    # ---- 7. empresas
    try:
        p=[]; dv=ac["agenda"]["div"]; ph=[x for x in dv if x.get("pg")==HOJE.isoformat()]; ps=[x for x in dv if x.get("pg") and HOJE.isoformat()<x["pg"]<=(HOJE+timedelta(7)).isoformat()]; rs=[x for x in ac["agenda"]["res"] if x["d"]<=(HOJE+timedelta(14)).isoformat()]
        un=lambda L:lista(list(dict.fromkeys(x["nc"] for x in L))[:8])
        if ph: p.append(f"Pagam proventos hoje: {un(ph)}.")
        if ps: p.append(f"Nos próximos sete dias, há pagamentos previstos de {un(ps)}. É dinheiro novo na conta do investidor.")
        p.append(f"Balanços nas próximas duas semanas, com datas estimadas: {un(rs)}." if rs else (f"Não há balanço das 50 maiores nas próximas duas semanas. O primeiro previsto é o de {ac['agenda']['res'][0]['nc']}, em {dma(ac['agenda']['res'][0]['d'])}." if ac["agenda"]["res"] else ""))
        sec("empresas","Empresas e mercado B2B",p,top(emp.get("brasil"),emp.get("globais"),emp.get("b2b"),emp.get("cases"),n=5,h=48)+top(emp.get("rj"),n=1,h=96),ir="emp")
    except Exception as e: print("  parte empresas:",type(e).__name__,str(e)[:120]); FALHAS.append("relatorio: empresas")
    # ---- 8. bancos
    try:
        bk=sorted([fechado(x) for x in ac.get("bancos",[])],key=lambda x:-x["dia"]); p=[]
        if bk: p.append("Na bolsa, os bancos fecharam assim: "+lista([f"{x['nc']} {pc(x['dia'])}" for x in bk])+".")
        if HOJE<date(2027,3,1): p.append(f"Na reforma tributária, faltam {(date(2027,3,1)-HOJE).days} dias para o início da cobrança da CBS, em 1º de março de 2027. Vale checar se o cliente já simulou o efeito no caixa.")
        if HOJE<=date(2026,12,31): p.append(f"Faltam {(date(2026,12,31)-HOJE).days} dias para o fim da isenção nas novas emissões de LCI e LCA. As feitas até 31/12/2026 seguem isentas até o vencimento.")
        sec("bancos","Bancos, meios de pagamento e reforma tributária",p,top(fin.get("bancos"),fin.get("ceos"),*[v["n"] for v in fin.get("bancos_",{}).values()],n=4,h=48)+top(fin.get("pix"),fin.get("adquirencia"),fin.get("cash"),fin.get("credito"),n=3,h=72),ir="fin")
    except Exception as e: print("  parte bancos:",type(e).__name__,str(e)[:120]); FALHAS.append("relatorio: bancos")
    # ---- 9. IA
    try:
        inn=top(ia.get("ianovas"),*(ia.get("ferr",{}).values()),n=4,h=48); inb=[x for x in top(ia.get("iabancos"),ia.get("ianeg"),ia.get("iaseg"),n=4,h=120) if x["u"] not in {y["u"] for y in inn}][:3]
        dic=json.loads((RAIZ/"conteudo"/"ia_dicas.json").read_text()); dd=dic[(HOJE-date(1970,1,1)).days%len(dic)]
        sec("ia","Mundo das IAs",[f"Ideia de produtividade de hoje: {dd['t'].lower()}. {dd['p']} O pedido pronto para copiar está na categoria Mundo das IAs.","Lembrete: não coloque nome, documento ou dado de cliente em ferramenta que o seu banco não aprovou."],inn+inb,ir="ia")
    except Exception as e: print("  parte IA:",type(e).__name__,str(e)[:120]); FALHAS.append("relatorio: IA")
    # ---- 10. agenda
    try:
        lin=lambda x:f"{x['h']+', ' if x.get('h') else ''}{x['t']} ({x['p']})"+(f", previsão {x['prev']}" if x.get("prev") else "")
        tab=[[quando(x["d"]),lin(x),x["imp"]] for x in hojeag+[x for x in prox if x["imp"]!="baixa"]][:16]
        fut_=re.compile(r"\b(deve|devem|vai|vão|prevê|previst|amanhã|próxim|a partir de|calendário|entra em vigor|começa|2027)\b",re.I); us_={n["u"] for s in S for n in s["n"]}
        rad=[x for x in top(*[v for g in(inv,emp,fin) for v in g.values() if isinstance(v,list)],n=80,h=40) if fut_.search(x["t"]) and not re.search(r"série a|estádio|futebol|campeonat|copa ",x["t"],re.I) and x["u"] not in us_][:5]
        sec("agenda","Agenda de hoje e dos próximos dias",[f"Hoje há {len(hojeag)} evento{'s' if len(hojeag)!=1 else ''} no calendário econômico." if hojeag else "Hoje não há indicador relevante no calendário.","Abaixo, o que já está marcado e notícias que apontam para os próximos dias."],rad,tab,ir="agenda")
    except Exception as e: print("  parte agenda:",type(e).__name__,str(e)[:120]); FALHAS.append("relatorio: agenda")
    # ---- 11. conexoes
    try:
        K=[]
        if rf and real is not None: K.append(["Juros, bolsa e crédito",f"Com juro real perto de {br(real,1)}%, a renda fixa disputa espaço com a bolsa e o crédito segue caro. Para a empresa, isso torna o caixa ocioso mais visível e a escolha do prazo mais importante. Para a pessoa física, travar taxa por mais tempo só faz sentido se o dinheiro puder ficar até o vencimento."])
        dl=pt.get("mes") if pt.get("mes") is not None else us and us["mes"]
        if dl is not None and pe and pe.get("mes") is not None: 
            cs="Dólar e petróleo subindo juntos costumam pressionar combustível, frete e inflação." if dl>.5 and pe["mes"]>1 else "Dólar e petróleo em queda costumam aliviar combustível, frete e inflação." if dl<-.5 and pe["mes"]<-1 else "Quando dólar e petróleo andam em direções opostas, o efeito sobre combustível e frete tende a se compensar em parte."
            K.append(["Câmbio, petróleo e inflação",f"No mês, o dólar varia {pc(dl)} e o Brent {pc(pe['mes'])}. {cs} Transportadoras, distribuidores e importadores sentem primeiro."])
        if so and dl is not None: K.append(["Campo, câmbio e crédito",f"A soja varia {pc(so['mes'])} no mês em dólar. Para o produtor, o que conta é o preço em reais, que depende também do câmbio. É hora de perguntar quanto da safra já tem preço travado."])
        if nq and sp: K.append(["Tecnologia, IA e bolsas",f"O Nasdaq, que concentra empresas de tecnologia, fez {pc(nq['dia'])} contra {pc(sp['dia'])} do S&P 500. "+("Quando ele anda na frente, o apetite por tecnologia e IA costuma estar maior." if nq["dia"]>sp["dia"] else "Quando ele fica atrás, o investidor costuma estar mais cauteloso com tecnologia e IA.")])
        al=[x for x in hojeag+prox if x["imp"]=="alta"]
        if al: K.append(["O que pode mudar o cenário",f"O próximo dado de peso é {al[0]['t']} ({al[0]['p']}), {quando(al[0]['d'])}. Toque nele na agenda para ver o que significa um número acima ou abaixo do esperado."])
    except Exception as e: print("  parte conexoes:",type(e).__name__,str(e)[:120]); FALHAS.append("relatorio: conexoes")
    # ---- resumo
    if ib: R.append(f"Fechamento de {dma(ib['dt'])}: Ibovespa {pc(ib['dia'])}, aos {br(ib['p'],0)} pontos."+(f" S&P 500 {pc(sp['dia'])}" if sp else "")+(f" e Nasdaq {pc(nq['dia'])}." if sp and nq else "." if sp else ""))
    if pt.get("dia") is not None or us: R.append(f"Dólar a R$ {br(pt.get('v') or us['p'],2)} ({pc(pt['dia'] if pt.get('dia') is not None else us['dia'])})"+(f". Brent a US$ {br(pe['p'])} ({pc(pe['dia'])})." if pe else "."))
    if rf: R.append(f"Selic em {br(rf['meta']['v'])}%, CDI em {br(rf['cdi']['aa'])}% e IPCA de 12 meses em {br(rf['ipca']['m12'])}%.")
    R.append("Hoje na agenda: "+lista([f"{x['t']} ({x['p']})" for x in sorted(hojeag,key=lambda x:{"alta":0,"média":1}.get(x["imp"],2))[:3]])+"." if hojeag else "Agenda econômica leve hoje.")
    if al and al[0]["d"]!=HOJE.isoformat(): R.append(f"Fique de olho: {al[0]['t']}, {quando(al[0]['d'])}"+(f", às {al[0]['h']}" if al[0].get("h") else "")+".")
    ec=next((s["n"] for s in S if s["k"]=="economia"),[])
    if ec: R.append(f"Em destaque: {ec[0]['t']} ({ec[0]['f']}).")
    if inn: R.append(f"No mundo das IAs: {inn[0]['t']} ({inn[0]['f']}).")
    painel=[[x["n"],br(x["p"],0 if x["p"]>=1000 else 2),x["dia"],x.get("mes"),x.get("ano")] for x in [ib,sp,nq,dj,fechado(acha(I,"^STOXX50E")),fechado(acha(I,"000001.SS")),fechado(acha(I,"^N225"))] if x]
    if pt.get("dia") is not None: painel.append(["Dólar PTAX",br(pt["v"],4),pt["dia"],pt["mes"],pt["ano"]])
    painel+=[[x["n"],br(x["p"]),x["dia"],x.get("mes"),x.get("ano")] for x in(eu,pe,mi,ou,so) if x]
    fim=HOJE.weekday()>=5
    abre=f"{DIAS[HOJE.weekday()].capitalize()}, {HOJE.day} de {MES[HOJE.month-1]} de {HOJE.year}. "+("É fim de semana e os mercados estão fechados. Aproveite para revisar o que passou e preparar a semana." if fim else "Este é o seu ponto de partida: o que fechou, o que muda hoje e como os assuntos se ligam na conversa com o cliente.")
    return dict(abre=abre,hora=AGORA.strftime("%H:%M"),resumo=R,painel=painel,secoes=S,conexoes=K)
