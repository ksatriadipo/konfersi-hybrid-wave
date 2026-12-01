import json, sys
from pathlib import Path
S = Path(sys.argv[1])
d = json.loads((S / "data.json").read_text(encoding="utf-8"))
blob = json.dumps(d, ensure_ascii=False).replace("</", "<" + chr(92) + "/")
html = (S / "template.html").read_text(encoding="utf-8").replace("__DATA__", blob)
out = Path(sys.argv[2]); out.write_text(html, encoding="utf-8", newline="\n")
print(out, round(out.stat().st_size / 1024), "KB")
