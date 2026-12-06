"""Optional explanatory article sections; never treat structural checks as fact review."""
import re
KINDS={"background","concept","mechanism","comparison","example","meaning","limitations"}
def check_deep_dive(sections):
    if not isinstance(sections,list) or not 3<=len(sections)<=7:raise ValueError("deep dive section count")
    seen=set()
    for a in sections:
        if not isinstance(a,dict) or set(a)!={"kind","heading","body"}:raise ValueError("deep dive fields")
        if a["kind"] not in KINDS or a["kind"] in seen:raise ValueError("deep dive kind")
        seen.add(a["kind"])
        for k,lo,hi in (("heading",4,45),("body",40,650)):
            v=a[k]
            if not isinstance(v,str) or not lo<=len(v)<=hi or re.search(r"[<>]|https?://",v):raise ValueError("deep dive text")
    if "background" not in seen or "meaning" not in seen:raise ValueError("deep dive missing context")
    return sections
def enhance_template(template):
    # Production renderer now handles deepDive, metrics, figures and references natively.
    if "function showNewsArticle(n)" in template and "Array.isArray(n.deepDive)" in template and "dd-metrics" in template:
        return template
    marker="add('h2','어떻게 활용할까?');"
    if template.count(marker)!=1:raise ValueError("article renderer changed; review template")
    code="if(Array.isArray(n.deepDive)){for(const section of n.deepDive){add('h2',section.heading);for(const para of section.body.split('\\n').filter(Boolean)){add('p',para);}}}"
    return template.replace(marker,code+marker).replace("add('div','AI 뉴스 · OpenAI','kicker')","add('div','AI 뉴스 · '+n.sourceName,'kicker')")
