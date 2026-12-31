import re
from .models import Evidence

STOP = set('a an the is are was were did do does how what which who when where why of in on for to and or by with me my you your i it its tell about can could please show explain compare leo cor leocor'.split())
ALIASES = {'reliable':'reliability','testing':'tests','test':'tests','deploy':'deployment','deployed':'deployment','hallucinations':'hallucination','validated':'validation','validate':'validation','exports':'export','metrics':'metric','systems':'system'}

def tokens(text: str):
    return {ALIASES.get(t,t) for t in re.findall(r'[a-z0-9]+',text.lower()) if t not in STOP}

def retrieve(question: str, evidence: list[Evidence], limit: int = 5):
    q = tokens(question)
    if not q:
        return []
    scored = []
    for e in evidence:
        if e.status != 'documented':
            continue
        key = tokens(' '.join([e.project_id,e.title,*e.tags]))
        body = tokens(e.claim + ' ' + e.source)
        score = 3*len(q & key) + len(q & body)
        if score:
            scored.append((score,e.id,e))
    return [e for _,_,e in sorted(scored,key=lambda v:(-v[0],v[1]))[:limit]]
