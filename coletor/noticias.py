from base import *
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import quote
CONF="""valor.globo globo.com g1.globo infomoney exame.com estadao folha.uol uol.com cnnbrasil reuters bloomberglinea bloomberg agenciabrasil ebc.com
moneytimes neofeed braziljournal investnews seudinheiro istoedinheiro forbes epocanegocios pegn.globo veja.abril poder360 metropoles terra.com r7.com band.com sbtnews jovempan
gazetadopovo gauchazh zerohora correiobraziliense em.com.br otempo.com oglobo atarde.com correio24horas ibahia bahianoticias bnews diariodonordeste opovo jc.uol jc.ne10 diariodepernambuco folhape tribunadonorte
nsctotal ndmais oliberal acritica d24am campograndenews midiamax olhardireto gazetaweb cadaminuto infonet jornaldaparaiba al.com cidadeverde meionorte oimparcial imirante folhadelondrina
tribunapr bemparana jornaldocomercio amanha.com folhavitoria agazeta.com jornalopcao dm.com.br gazetadigital rondoniaovivo folhabv roraimaemtempo jornaldotocantins gazetadocerrado ac24horas selesnafes diariodoamapa
finsidersbrasil mobiletime convergenciadigital tiinside itforum canaltech tecnoblog olhardigital startse startups.com febraban bcb.gov gov.br b3.com cvm.gov anbima ibge.gov fiemg fiesp fieb cni portaldaindustria sebrae senado camara stf
jota.info conjur migalhas portaldareformatributaria reformatributaria.com contabeis cenariomt canalrural globorural agrolink noticiasagricolas embrapa theagribiz panoramafarmaceutico
investing.com ft.com wsj.com cnbc economist nytimes washingtonpost bbc dw.com elpais france24 rfi.fr euronews lemonde swissinfo xinhua scmp nikkei asiatimes ansa lusa publico.pt expresso.pt eco.sapo jornaldenegocios
suno.com maisretorno arenadopavini capitalaberto monitormercantil sunoresearch investalk timesbrasil inteligenciafinanceira borainvestir trademap einvestidor brasil247 cartacapital brasildefato meioemensagem mundodomarketing mercadoeconsumo novarejo ecommercebrasil transporteebrasil cnt.org abecip abecs abrasce automotivebusiness megawhat epbr eixos petronoticias canalenergia brasilenergia saudebusiness medicinasa construcaomercado sinduscon cbic turismo panrotas""".split()
BLOQ="wikipedia youtube.com facebook instagram tiktok linkedin reclameaqui jusbrasil apostas bet casino".split()
VISTOS={}
def rss(q,dias=2,n=10,estrito=True):
    u=f"https://news.google.com/rss/search?q={quote(q+f' when:{dias}d')}&hl=pt-BR&gl=BR&ceid=BR:pt-419"
    raiz=ET.fromstring(pega(u).content); its=[]; tit=[]
    for i,x in enumerate(raiz.iter("item")):
        src=x.find("source"); f=(src.text or "") if src is not None else ""; dom=(src.get("url") or "").lower() if src is not None else ""
        t=(x.findtext("title") or "").strip()
        if f and t.endswith(" - "+f): t=t[:-len(f)-3].strip()
        if len(t)<25 or any(b in dom for b in BLOQ): continue
        ok=any(c in dom for c in CONF)
        try: d=parsedate_to_datetime(x.findtext("pubDate")).astimezone(TZ)
        except Exception: continue
        its.append(dict(t=t,f=f,u=x.findtext("link"),d=d.isoformat(timespec="minutes"),ok=ok,_i=i))
    its.sort(key=lambda a:(not a["ok"],a["_i"]//6,-datetime.fromisoformat(a["d"]).timestamp()))
    out=[]
    for a in its:
        if estrito and not a["ok"]: continue
        w=set(p for p in norm(a["t"]).split() if len(p)>3)
        if any(len(w&v)>=0.55*min(len(w),len(v)) for v in tit if v and w): continue
        tit.append(w); a.pop("_i"); out.append(a)
        if len(out)>=n: break
    out.sort(key=lambda a:a["d"],reverse=True)
    for a in out: a.pop("ok")
    return out
def lote(mapa,**k):
    """mapa: chave -> consulta (str) ou (consulta, dias)"""
    def um(kv):
        c,q=kv; dias=2
        if isinstance(q,tuple): q,dias=q
        for dd in (dias,dias*4):
            try:
                r=rss(q,dd,**k)
                if len(r)>=3: return c,r
            except Exception as e: r=[]; print("  rss",c,str(e)[:80])
        return c,r
    with ThreadPoolExecutor(4) as ex: return dict(ex.map(um,mapa.items()))
GERAL={"brasil":"economia brasileira","bolsaBR":"Ibovespa","juros":"Selic Copom juros futuros","rendafixa":("renda fixa CDB LCI LCA debêntures Tesouro Direto",3),
"economistas":("economistas projeção Itaú BBA OR Bradesco OR Santander OR XP OR BTG Selic PIB inflação",4),"coe":("COE certificado de operações estruturadas",20),"fundos":("fundos de investimento captação Anbima",5),"previdencia":("previdência privada PGBL VGBL",6),"cripto":"bitcoin criptomoedas","commodities":"petróleo preço OR minério de ferro OR soja cotação","dividendos":("dividendos ações pagamento",4),
"promessas":("carteira recomendada ações",10),"contas":("conta digital rendimento CDI",12)}
BOLSAS={"eua":"Wall Street S&P 500 Nasdaq Dow Jones","europa":("bolsas da Europa",4),"china":("bolsas China Xangai Hong Kong Hang Seng",3),"japao":("Nikkei OR Tóquio bolsa",5)}
CONT={"namerica":"economia Estados Unidos Fed Trump tarifas","lamerica":("economia América Latina Argentina México Chile",3),"europa":("economia Europa zona do euro BCE",3),"asia":("economia China Japão Índia",3),"africa":("economia África África do Sul Nigéria",8),"oceania":("economia Austrália Nova Zelândia",12)}
EMP={"globais":"Apple OR Microsoft OR Amazon OR Tesla OR Google negócios","brasil":"empresa aquisição OR expansão OR fábrica investimento milhões","b2b":("pequenas e médias empresas",5),"altaqueda":("setor cresce OR setor recua",5),"cases":("fundador empresa fatura milhões",10),"rj":("recuperação judicial empresa",4),"top20eua":"Nvidia OR Alphabet OR Meta OR Broadcom ações","top20china":("Alibaba OR Tencent OR BYD OR Xiaomi",5)}
SET={"agro":"agronegócio","alimentos":"indústria de alimentos e bebidas","varejo":"varejo vendas lojas","atacado":"atacarejo OR atacadista OR distribuidora","construcao":"construção civil imóveis incorporadora","industria":"indústria produção industrial CNI","saude":"hospitais OR planos de saúde OR farmácias","educacao":"educação ensino superior escolas empresas","tecnologia":"tecnologia software inteligência artificial empresas Brasil","energia":"energia elétrica solar leilão","petroleo":"petróleo gás combustíveis postos","logistica":"transporte logística frete rodoviário","automotivo":"setor automotivo veículos concessionárias","turismo":"turismo hotelaria bares restaurantes","mineracao":"mineração OR siderurgia","moda":"setor têxtil OR varejo de moda","quimico":"indústria química OR fertilizantes","telecom":"telecomunicações provedores internet 5G","servicos":"setor de serviços empresas emprego","contabil":"contabilidade OR contadores"}
UF={"AC":"Acre","AL":"Alagoas","AP":"Amapá","AM":"Amazonas","BA":"Bahia","CE":"Ceará","DF":"Distrito Federal","ES":"Espírito Santo","GO":"Goiás","MA":"Maranhão","MT":"Mato Grosso","MS":"Mato Grosso do Sul","MG":"Minas Gerais","PA":"Pará","PB":"Paraíba","PR":"Paraná","PE":"Pernambuco","PI":"Piauí","RJ":"Rio de Janeiro","RN":"Rio Grande do Norte","RS":"Rio Grande do Sul","RO":"Rondônia","RR":"Roraima","SC":"Santa Catarina","SP":"São Paulo","SE":"Sergipe","TO":"Tocantins"}
BANCOS={"itau":("Itaú Unibanco","Itaú"),"bradesco":("Bradesco","Bradesco"),"bb":("Banco do Brasil","\"Banco do Brasil\""),"santander":("Santander Brasil","Santander Brasil"),"caixa":("Caixa","\"Caixa Econômica\""),"btg":("BTG Pactual","\"BTG Pactual\""),"nubank":("Nubank","Nubank"),"inter":("Inter","\"Banco Inter\" OR \"Inter&Co\""),"safra":("Safra","\"Banco Safra\""),"c6":("C6 Bank","\"C6 Bank\""),"sicredi":("Sicredi e Sicoob","Sicredi OR Sicoob"),"bnb":("Banco do Nordeste","\"Banco do Nordeste\"")}
FIN={"bancos":"bancos brasileiros OR Febraban","global":("JPMorgan OR Goldman OR HSBC OR Citi OR UBS banco global",3),"adquirencia":("Stone OR Cielo OR Getnet OR PagBank OR maquininha",6),"cash":("duplicata escritural OR \"cash management\" OR recebíveis",15),"pix":"Pix Banco Central","reforma":"reforma tributária CBS IBS split payment","agencias":("agências bancárias fechamento OR inauguração OR \"nova agência\"",15),"ceos":("CEO Itaú OR Bradesco OR Santander OR \"Banco do Brasil\" OR Nubank OR BTG entrevista diz presidente do banco",6),"vps":("vice-presidente OR diretor executivo Itaú OR Bradesco OR Santander OR \"Banco do Brasil\" OR Caixa",8),"credito":("crédito para empresas",6)}
IA={"ianovas":"\"inteligência artificial\"","iaprod":("\"inteligência artificial\" produtividade OR trabalho OR profissionais",7),"iabancos":("\"inteligência artificial\" bancos OR banco OR fintech",7),"ianeg":("\"inteligência artificial\" pequenas empresas OR varejo OR indústria OR vendas",7),"iaseg":("golpe \"inteligência artificial\" OR deepfake",7),"ialei":("\"inteligência artificial\" regulação OR projeto de lei OR ANPD",12)}
FERR={"chatgpt":"ChatGPT OR OpenAI","gemini":"Google Gemini IA","claude":"Anthropic Claude","copilot":"Microsoft Copilot IA","outras":("NotebookLM OR Perplexity OR DeepSeek OR Grok OR \"Meta AI\"",5)}
RIA=re.compile(r"\bIAs?\b|\bAI\b|[Ii]ntelig[êe]ncia [Aa]rtificial|ChatGPT|OpenAI|Gemini|Claude|Anthropic|Copilot|NotebookLM|Perplexity|DeepSeek|Grok|[Dd]eepfake|Nvidia|chatbot|LLM")
INF={"nigro":("Thiago Nigro","\"Thiago Nigro\" OR \"Primo Rico\"","UCT4nDeU5pv1XIGySbSK-GgA"),"louzada":("Fábio Louzada","\"Fabio Louzada\" OR \"Eu me banco\"","UCtPYVULw4y2KqJCmh0YmtXQ"),"toro":("Rafael Toro","\"Rafael Toro\" investimentos","UCPgdSF873lbEObhyaHsXnrw"),"black":("Black Bankers","\"Black Bankers\"","UCCxsoI9bIZpqtrF3s-2m2_Q"),"cerqueira":("Ronaldo Cerqueira","\"Ronaldo Cerqueira\" banco OR bancário",None)}
def videos(cid,n=5):
    r=ET.fromstring(pega("https://www.youtube.com/feeds/videos.xml?channel_id="+cid).content); a="{http://www.w3.org/2005/Atom}"; m="{http://search.yahoo.com/mrss/}"; o=[]
    for e in r.findall(a+"entry")[:n]:
        v=e.find(".//"+m+"statistics")
        o.append(dict(t=e.findtext(a+"title"),u=e.find(a+"link").get("href"),d=e.findtext(a+"published"),img=e.find(".//"+m+"thumbnail").get("url"),v=int(v.get("views")) if v is not None else None))
    return o
def coleta():
    inv=lote(GERAL,n=10); inv["bolsas"]=lote(BOLSAS,n=6); inv["cont"]=lote(CONT,n=7); salva("inv",inv)
    emp=lote(EMP,n=10); emp["setores"]=lote({k:(v,3) for k,v in SET.items()},n=9); salva("emp",emp)
    fin=lote(FIN,n=10)
    fin["bancos_"]={k:dict(nome=BANCOS[k][0],n=v) for k,v in lote({k:(v[1]+" banco",3) for k,v in BANCOS.items()},n=12).items()}
    res=lote({k:(v[1]+" lucro OR resultado OR guidance OR estratégia",60) for k,v in BANCOS.items()},n=12)
    CH={"itau":"itau","bradesco":"bradesco","bb":"banco do brasil|bbas3","santander":"santander|sanb11","caixa":"caixa","btg":"btg","nubank":"nubank|roxo34","inter":"inter co|banco inter|inbr32|inter ","safra":"safra","c6":"c6","sicredi":"sicredi|sicoob","bnb":"nordeste|bnb"}
    so=lambda k,L:[a for a in L if re.search(CH[k],norm(a["t"]))]
    for k in fin["bancos_"]: fin["bancos_"][k]["n"]=so(k,fin["bancos_"][k]["n"])
    for k,v in res.items(): fin["bancos_"][k]["res"]=so(k,v)[:6]
    ni=lote({k:(v[1],20) for k,v in INF.items()},n=12,estrito=False)
    ni={k:[a for a in v if norm(INF[k][0]) in norm(a["t"]) and not re.search(r"mans|fam[ií]lia|esposa|Cardi|filh",a["t"],re.I)][:5] for k,v in ni.items()}
    fin["influ"]={}
    for k,(nome,_,cid) in INF.items():
        fin["influ"][k]=dict(nome=nome,canal=cid,n=ni.get(k,[]),v=tenta("yt "+k,lambda:videos(cid),[]) if cid else [])
    fin["agencias"]=[a for a in fin["agencias"] if re.search(r"ag[êe]nci|loja|unidade|plataforma",a["t"],re.I)]
    salva("fin",fin)
    so=lambda L:[a for a in L if RIA.search(a["t"]) and not re.search(r"filme|\bastro\b|atriz|\bator\b|papai noel|hollywood|presentes de natal|fortnite|casar|terror|novela|cantor",a["t"],re.I)]
    ia={k:so(v)[:12] for k,v in lote(IA,n=20).items()}; ia["ferr"]={k:so(v)[:8] for k,v in lote(FERR,n=14).items()}; salva("ia",ia)
    est=lote({k:(f"{v} economia OR empresas OR investimento"+(' -"Casas Bahia"' if k=="BA" else ""),3) for k,v in UF.items()},n=10,estrito=False); salva("est",{"uf":{k:[a for a in v if not re.search(r"casas bahia|futebol|atl[ée]tico|brasileir[ãa]o|\breforç|t[ée]cnico d|contrata[çc][ãa]o do|gols?\b|campeonat|s[ée]rie [abc]\b",a["t"],re.I)] for k,v in est.items()},"nomes":UF})
    return inv,emp,fin,est,ia
def destaques(*grupos,n=8,horas=30):
    """agrupa manchetes parecidas de veiculos diferentes: quanto mais veiculos, mais relevante"""
    cl=[]; lim=AGORA-timedelta(hours=horas); par=set("para como mais sobre apos ante entre pode deve será serao hoje ontem nesta neste veja quais quando ainda anos empresa empresas brasil mercado economia milhoes bilhoes".split())
    for L in grupos:
        for a in L:
            if datetime.fromisoformat(a["d"])<lim: continue
            w=set(p[:7] for p in norm(a["t"]).split() if len(p)>3 and p not in par)
            for c in cl:
                if len(w&c["w"])>=3 and len(w&c["w"])>=.34*min(len(w),len(c["w"])):
                    c["fs"].add(a["f"]); break
            else: cl.append(dict(a=a,w=w,fs={a["f"]}))
    cl.sort(key=lambda c:(-len(c["fs"]),-datetime.fromisoformat(c["a"]["d"]).timestamp()))
    return [dict(c["a"],n=len(c["fs"])) for c in cl[:n]]
