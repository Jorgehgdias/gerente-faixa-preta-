import requests, re, json, os, time, unicodedata, math
from datetime import datetime, date, timedelta, timezone
from zoneinfo import ZoneInfo
from pathlib import Path
from email.utils import parsedate_to_datetime
import xml.etree.ElementTree as ET
TZ=ZoneInfo("America/Sao_Paulo"); AGORA=datetime.now(TZ); HOJE=AGORA.date()
RAIZ=Path(__file__).resolve().parent.parent; DADOS=RAIZ/"site"/"dados"
S=requests.Session(); S.headers["User-Agent"]="Mozilla/5.0 (compatible; GerenteFaixaPreta/1.0)"
def pega(url,tent=3,**k):
    k.setdefault("timeout",40)
    for i in range(tent):
        try:
            r=S.get(url,**k)
            if r.status_code==200: return r
            err=f"HTTP {r.status_code}"
        except Exception as e: err=str(e)[:120]
        if i<tent-1: time.sleep(2*(i+1))
    raise RuntimeError(f"{url[:90]} -> {err}")
def limpo(x):
    if isinstance(x,dict): return {k:limpo(v) for k,v in x.items()}
    if isinstance(x,(list,tuple)): return [limpo(v) for v in x]
    if hasattr(x,"item"): x=x.item()
    if isinstance(x,float): return None if (math.isnan(x) or math.isinf(x)) else round(x,6)
    if isinstance(x,(date,datetime)): return x.isoformat()
    return x
def salva(nome,obj):
    DADOS.mkdir(parents=True,exist_ok=True)
    obj["atualizado"]=AGORA.isoformat(timespec="minutes")
    (DADOS/f"{nome}.json").write_text(json.dumps(limpo(obj),ensure_ascii=False,separators=(",",":")))
def le(nome):
    try: return json.loads((DADOS/f"{nome}.json").read_text())
    except Exception: return {}
def norm(s): return re.sub(r"[^a-z0-9 ]"," ",unicodedata.normalize("NFD",s.lower()).encode("ascii","ignore").decode())
FALHAS=[]
def tenta(nome,f,padrao=None):
    t=time.time()
    try: r=f(); print(f"ok   {nome} {time.time()-t:.0f}s",flush=True); return r
    except Exception as e:
        print(f"FALHA {nome}: {type(e).__name__} {str(e)[:200]}",flush=True); FALHAS.append(nome); return padrao
