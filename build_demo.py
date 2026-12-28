"""Build the browser-only GitHub Pages demo from the local UI and rule set."""
import ast
import json
from pathlib import Path
from guides import GUIDES

tree = ast.parse(Path("app.py").read_text(encoding="utf-8-sig"))
route = next(f for f in tree.body if getattr(f, "name", "") == "route")
rules = []
for condition in route.body[1:]:
    call = next(n for n in ast.walk(condition.test) if isinstance(n, ast.Call) and getattr(n.func,"attr","")=="search")
    rules.append([call.args[0].value, ast.literal_eval(condition.body[0].value)])

script = r"""
function lookup(question){
 const raw=question.toLowerCase(), q=(raw.match(/[a-z0-9]+/g)||[]).join(' ');
 for(const [pattern,answer] of rules){
   const privacy=answer[0]==='Privacy';
   if((privacy && raw.includes('@')) || new RegExp(pattern).test(privacy?raw:q))
     return [...answer,'Safety check'];
 }
 const hits=Object.keys(guides).filter(name=>new RegExp('\\b(?:'+guides[name][1]+')\\b').test(raw));
 if(hits.length!==1)return ['Choose one topic','Include one library topic. For personal concerns, consult a clinician.','','Scope check'];
 const name=hits[0], guide=guides[name];
 const i=/symptom|sign|feel like|recognise|recognize/.test(raw)?1:
    /self.care|prevent|help|manage|relieve|cope|tips|avoid/.test(raw)?2:0;
 return [name,guide[i+2],'https://www.nhs.uk/conditions/'+guide[0]+'/','Browser search / '+['Overview','Symptoms','Self-care'][i]];
}
function ask(q){
 const data=lookup(q);
 box.value=data[2]?q:'';
 display(...data)
}
"""
html = Path("index.html").read_text(encoding="utf-8-sig")
html = html[:html.index("async function ask")] + "const guides="+json.dumps(GUIDES)+",rules="+json.dumps(rules)+";\n"+script+html[html.index("el('form').onsubmit"):]
html = html[:html.index("reset();fetch")] + """reset();Object.keys(guides).forEach(n=>button(el('aside'),n,()=>ask(n)))
</script></html>"""
html = html.replace('HEALTH EDUCATION','BROWSER DEMO').replace('<article>', '''<div style="margin-top:14px;font-size:14px">Questions stay in your browser. This demo uses keyword rules. <a href="https://github.com/rishav98909/HealthGuide-AI-Multi-Agent-System">Python &amp; AutoGen version ↗</a></div><article>''')
Path("docs").mkdir(exist_ok=True)
Path("docs/index.html").write_text(html,encoding="utf-8")
