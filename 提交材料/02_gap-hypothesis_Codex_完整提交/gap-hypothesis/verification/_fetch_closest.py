from pathlib import Path
from urllib.request import urlopen, Request
from urllib.error import URLError,HTTPError
from urllib.parse import urljoin
import html,json,re,subprocess
out=Path(__file__).resolve().parent
u="https://fhssjournal.org/index.php/ojs/article/view/528"
pdfs=["https://fhssjournal.org/index.php/ojs/article/download/528/490","https://fhssjournal.org/index.php/ojs/article/view/528/490"]
h={"User-Agent":"Mozilla/5.0"}
try:
    alt="https://paper.fhssjournal.org/articles/6-2-research-on-the-impact-of-the-dual-pilot-policy-on-corporate/"
    with urlopen(Request(alt,headers=h),timeout=9) as f:
        web=f.read().decode("utf-8","replace")
    pdfs.extend(urljoin(alt,html.unescape(x)) for x in re.findall(r'href=["\x27]([^"\x27]+\.pdf[^"\x27]*)',web,re.I))
except (URLError,TimeoutError):
    pass
found=False
for link in dict.fromkeys(pdfs):
    try:
        with urlopen(Request(link,headers=h),timeout=12) as resp:
            b=resp.read(10_000_000)
        if not b.startswith(b"%PDF-"):
            print("not PDF",link)
            continue
        tgt=out/"chen-zhang-2026.pdf"
        tgt.write_bytes(b)
        text=subprocess.run(["pdftotext","-enc","UTF-8","-layout",str(tgt),"-"],capture_output=True,check=True).stdout.decode("utf-8","replace")
        keywords=re.compile(r"implementation order|policy sequence|first implementing|sequence of|implements? (?:the )?low.carbon|pilot .{0,20} first|policy implementation sequence",re.I)
        selected=[]
        for i,page in enumerate(text.split("\f"),1):
            if i==1 or keywords.search(" ".join(page.split())):
                selected.append(f"## Physical page {i}\n"+page[:8200])
        (out/"_chen_zhang_extract.md").write_text("\n\n".join([link,*selected]),encoding="utf-8")
        print("PASS Chen Zhang PDF",len(b),"selected",len(selected),link)
        found=True
        break
    except HTTPError as err: print("HTTP",err.code,link)
    except (URLError,TimeoutError) as err: print(type(err).__name__,link)
if not found:
    print("LIMIT Chen Zhang full text unreachable")
doi="10.1016/j.eneco.2026.109738"
try:
    with urlopen(Request("https://api.crossref.org/works/"+doi,headers=h),timeout=10) as response:
        x=json.load(response)["message"]
    print("forward hit metadata",x.get("title"),x.get("published"),x.get("published-online"),x.get("URL"))
except HTTPError as err: print("forward hit Crossref HTTP",err.code)
except (URLError,TimeoutError) as err: print("forward hit Crossref",type(err).__name__)
