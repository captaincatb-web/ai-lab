from pathlib import Path
p=Path(__file__).resolve().parent
s=(p/"template.html").read_text(encoding="utf-8")
assert s.count("/*__CONTENT_BLOCK__*/")==1
(p/"index.html").write_text(s.replace("/*__CONTENT_BLOCK__*/", (p/"content.js").read_text(encoding="utf-8")),encoding="utf-8")
