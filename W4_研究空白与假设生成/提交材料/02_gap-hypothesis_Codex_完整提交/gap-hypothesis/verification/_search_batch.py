from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode, quote
from urllib.request import Request, urlopen
import csv
import json
import os
import re
import time

folder = Path(__file__).resolve().parent
plans = {
"07": (
    ["energy policy mix instrument design implementation expenditure project China policy text measurement validation", "renewable energy policy mix policy intensity actual implementation administrative project approval provincial China", "能源政策组合 文本 强度 实际项目实施 资金拨付 指标 效度"],
    ["10.1016/j.respol.2026.105515", "10.1016/j.eneco.2023.107104"],
    ["implementation", "deployment", "expenditure", "project", "policy mix", "measurement"]),
"06": (
    ["policy mix feedback fiscal administrative socio political sustainability transitions China renewable energy", "China solar photovoltaics policy feedback local central fiscal administrative energy transition policy change", "中国 可再生能源 政策反馈 财政 行政 太阳能 政策调整"],
    ["10.1016/j.respol.2018.03.010", "10.1016/j.respol.2019.02.009"],
    ["feedback", "co-evolution", "governance", "solar", "policy mix"]),
"04": (
    ["China ETS domestic carbon leakage plant emissions relocation destination allowance rate based electricity dispatch overlapping policies", "measured carbon leakage China carbon trading pilot plant level emissions relocation output based allocation energy efficiency policy", "碳交易 试点 碳泄漏 厂址 排放 跨区域 配额 政策重叠"],
    ["10.1016/j.eneco.2024.107334", "10.1257/aer.20211455", "10.3386/w33197"],
    ["leakage", "relocation", "spillover", "allowance", "conglomerates"]),
"01": (
    ["China photovoltaic poverty alleviation project funding land approval local implementation multilevel governance project completion", "China low carbon city projects policy integration funds delay implementation local financing land renewable energy", "中国 光伏扶贫 项目 资金 拨付 审批 开工 执行 试点"],
    ["10.1016/j.cities.2021.103469", "10.1016/j.gloenvcha.2019.101993"],
    ["photovoltaic", "poverty", "implementation", "governance", "integration", "project"]),
"02": (
    ["China intellectual property demonstration low carbon city dual pilot green innovation policy implementation sequence timing staggered DID", "China low carbon city intellectual property demonstration policy sequencing green patents first treatment duration overlapping pilots", "知识产权示范 低碳城市 双试点 实施顺序 政策时长 绿色创新"],
    ["10.19571/j.cnki.1000-2995.2026.09.018", "10.1016/j.eneco.2025.109094"],
    ["green innovation", "dual pilot", "intellectual property", "sequence", "contamination"]),
}
api_key = os.environ.get("OPENALEX_API_KEY", "")
mail = os.environ.get("CROSSREF_MAILTO", "")
records = []
raw = []
def clean_doi(x):
    return x.lower().removeprefix("https://doi.org/").strip() if x else ""
def fetch(base, params):
    if "openalex.org" in base and api_key:
        params = params | {"api_key":api_key}
    if "crossref.org" in base and mail:
        params = params | {"mailto":mail}
    req = Request(base + ("?" + urlencode(params) if params else ""), headers={"User-Agent":"Literature-Verification/1.0", "Accept":"application/json"})
    try:
        with urlopen(req, timeout=13) as source:
            return json.load(source), None
    except HTTPError as e:
        return None, f"HTTP {e.code}"
    except (URLError, TimeoutError, json.JSONDecodeError) as e:
        return None, type(e).__name__
def as_cross(x):
    tt=x.get("title") or []
    return {"title":tt[0] if isinstance(tt,list) and tt else str(tt), "doi":clean_doi(x.get("DOI")), "year":(x.get("published",{}).get("date-parts") or [[None]])[0][0], "url":x.get("URL") or "", "journal":(x.get("container-title") or [""])[0]}
def as_open(x):
    src=(x.get("primary_location") or {}).get("source") or {}
    return {"title":x.get("title") or "", "doi":clean_doi(x.get("doi")), "year":x.get("publication_year"), "url":x.get("doi") or x.get("id"), "journal":src.get("display_name") or "", "openalex":x.get("id")}
def event(g, source, stage, query, datum, error, hits, converter):
    rows=[converter(x) for x in hits]
    records.append({"gap":g,"source":source,"stage":stage,"query":query,"total":datum,"returned":len(rows),"error":error,"date":datetime.now(timezone.utc).isoformat(timespec="seconds")})
    raw.extend({"gap":g,"source":source,"stage":stage,"query":query,"rank":i+1,**x} for i,x in enumerate(rows))
def search(g, source, q):
    if source=="Crossref":
        data,err=fetch("https://api.crossref.org/works",{"query.bibliographic":q,"rows":8,"select":"DOI,title,published,URL,container-title","filter":"until-pub-date:2026-12-04"})
        m=(data or {}).get("message",{})
        event(g,source,"query",q,m.get("total-results"),err,m.get("items",[]),as_cross)
    else:
        data,err=fetch("https://api.openalex.org/works",{"search":q,"per-page":8,"filter":"to_publication_date:2026-12-04"})
        event(g,source,"query",q,(data or {}).get("meta",{}).get("count"),err,(data or {}).get("results",[]),as_open)
def trace(g, doi):
    data,err=fetch("https://api.openalex.org/works/https://doi.org/"+quote(doi,safe="/."),{})
    if not data or not data.get("id"):
        alt,aerr=fetch("https://api.crossref.org/works/"+quote(doi,safe="/."),{})
        refs=(alt or {}).get("message",{}).get("reference",[])
        def ref(x):
            d=clean_doi(x.get("DOI"))
            return {"title":x.get("article-title") or x.get("unstructured") or "", "doi":d, "year":x.get("year"), "url":("https://doi.org/"+d) if d else "", "journal":x.get("journal-title")}
        event(g,"OpenAlex","forward",doi,None,err or "anchor unresolved",[],as_open)
        event(g,"Crossref","backward",doi,len(refs) if alt else None,aerr,refs[:20],ref)
        return
    w=data["id"].rsplit("/",1)[-1]
    fw,ferr=fetch("https://api.openalex.org/works",{"filter":"cites:"+w+",to_publication_date:2026-12-04","per-page":12,"sort":"publication_date:desc"})
    event(g,"OpenAlex","forward",doi,(fw or {}).get("meta",{}).get("count"),ferr,(fw or {}).get("results",[]),as_open)
    ids=[v.rsplit("/",1)[-1] for v in data.get("referenced_works",[])[:20]]
    if ids:
        bw,berr=fetch("https://api.openalex.org/works",{"filter":"openalex_id:"+"|".join(ids),"per-page":20})
        event(g,"OpenAlex","backward",doi,len(data.get("referenced_works",[])),berr,(bw or {}).get("results",[]),as_open)
    else:
        event(g,"OpenAlex","backward",doi,0,None,[],as_open)
tasks=[(g,s,q) for g,(qs,_,_) in plans.items() for s in ["Crossref","OpenAlex"] for q in qs]
traces=[(g,d) for g,(_,ds,_) in plans.items() for d in ds]
with ThreadPoolExecutor(max_workers=5) as pool:
    for f in [*(pool.submit(search,*j) for j in tasks),*(pool.submit(trace,*j) for j in traces)]:
        f.result()
ix=folder.parent/"11-corpus-index.tsv"
with ix.open(encoding="utf-8-sig") as f:
    for item in csv.DictReader(f,delimiter="\t"):
        blob=" ".join(item.get(k,"") for k in ("Title","Mechanism question","Unit / design","Result","Boundary")).lower()
        for g,(_,_,kw) in plans.items():
            score=sum(t in blob for t in kw)
            if score>=2:
                raw.append({"gap":g,"source":"Local Zotero index","stage":"local","query":" / ".join(kw),"rank":score,"title":item["Title"],"doi":"","url":"zotero://select/library/items/"+item["Zotero Key"],"journal":item["Journal and grade"]})
groups=defaultdict(list)
for row in raw:
    title=re.sub(r"[^\w]+","",row.get("title","").casefold())
    if row.get("doi") or title:
        groups[(row["gap"],row.get("doi") or title)].append(row)
merged=[]
for (g,_), items in groups.items():
    base=max(items,key=lambda d:(bool(d["title"]),bool(d.get("doi"))))
    merged.append({**base,"seen_in": sorted(set(f"{x['source']}:{x['stage']}" for x in items)), "ranks": sorted({x["rank"] for x in items if x["stage"]=="query"})})
(folder/"query-log.json").write_text(json.dumps(records,ensure_ascii=False,indent=2),encoding="utf-8")
(folder/"raw-hits.json").write_text(json.dumps(raw,ensure_ascii=False,indent=2),encoding="utf-8")
(folder/"deduplicated.json").write_text(json.dumps(merged,ensure_ascii=False,indent=2),encoding="utf-8")
print("PASS",len(records),"query/trace rows;",len(raw),"returned rows including local;",len(merged),"deduplicated DOI/title rows")
for g in plans:
    status={(x["source"],x["error"] or "OK") for x in records if x["gap"]==g}
    print(g,sorted(status))
