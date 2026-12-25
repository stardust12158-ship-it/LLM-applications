from pathlib import Path
import subprocess
import re

here = Path(__file__).resolve().parent
root=Path("ZOTERO_DATA/storage")
anchors=[
("07","Liu 2026 design","PMBMWG2M",[7,8]),
("07","Hu 2023 design","ZASSSG5M",[1]),
("06","Edmondson 2019 framework","SI6RV8G7",[6]),
("06","Huang 2019 solar water heating","XZHAER4X",[9,10]),
("04","Pan and Yu 2024","QQA8G6JF",[6]),
("04","Fischer Qu and Goulder NBER","5L6RLS9M",[2]),
("01","Wu et al. 2022 Cities","F3JRQFFG",[11,12]),
("01","Lo and Castan Broto 2019","D5CRNJE7",[11]),
("02","Li et al. 2026 dual pilot","VMRPBDAS",[7,8]),
]
allparts=["# Local original page extracts"]
backrefs={}
for gap,title,key,pages in anchors:
    source=next((root/key).glob("*.pdf"),None)
    if not source:
        allparts.append(f"## G-{gap} {title}\nPDF {key}: not found")
        continue
    run=subprocess.run(["pdftotext","-enc","UTF-8","-raw",str(source),"-"],capture_output=True,check=True)
    parts=run.stdout.decode("utf-8","replace").split("\f")
    allparts.append(f"## G-{gap} {title}, attachment {key}")
    for n in pages:
        cleaned="\n".join(l.strip() for l in parts[n-1].splitlines() if l.strip())
        allparts.append(f"### PDF physical page {n}\n"+cleaned[:3100])
    for n,p in enumerate(parts,1):
        m=re.search(r"(?mi)^\s*(References|\u53c2\u8003\u6587\u732e)[\s:：]*$",p)
        if m:
            refs=p[m.end():]+("\n"+parts[n] if n<len(parts) else "")
            backrefs[key]=(gap,title,n,refs[:8500])
            break
(here/"_local_packet.md").write_text("\n\n".join(allparts)+"\n",encoding="utf-8")
(here/"_anchor_backrefs.md").write_text("\n\n".join(f"## G-{g} {t} {k} starts p{p}\n{s}" for k,(g,t,p,s) in backrefs.items())+"\n",encoding="utf-8")
print("PASS local packets",len(anchors),"reference-list extracts",len(backrefs))
