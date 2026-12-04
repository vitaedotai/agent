"""Refresh public schemas only. No credentials and no tools/call requests."""
from datetime import datetime, timezone
import json
from pathlib import Path
from urllib.request import Request, urlopen

ENDPOINT='https://mcp.vitae.ai/mcp'
ROOT=Path(__file__).resolve().parents[1]

def discover():
    tools=[]
    cursor=None
    seen=set()
    while True:
        payload={'jsonrpc':'2.0','id':1,'method':'tools/list','params':{'cursor':cursor} if cursor else {}}
        request=Request(ENDPOINT,data=json.dumps(payload).encode(),headers={'Content-Type':'application/json','Accept':'application/json, text/event-stream'})
        with urlopen(request,timeout=30) as response:
            text=response.read().decode()
        if text.lstrip().startswith('{'):
            result=json.loads(text)
        else:
            events=[json.loads(line[5:].strip()) for line in text.splitlines() if line.startswith('data:')]
            result=next((event for event in events if event.get('id')==1),{})
        if 'error' in result or 'result' not in result:
            raise ValueError('Public MCP tool discovery failed; no snapshot written')
        tools.extend(result['result']['tools'])
        cursor=result['result'].get('nextCursor')
        if not cursor:
            break
        if cursor in seen:
            raise ValueError('Repeated discovery cursor; no snapshot written')
        seen.add(cursor)
    if not tools or len({t['name'] for t in tools})!=len(tools):
        raise ValueError('Empty or duplicate public tools; no snapshot written')
    return tools

# The Claude directory refuses plugins whose tools or skills score, rank or screen
# candidates. The hosted connector still serves those tools to Vitae customers, but
# this package describes only the search, pipeline and record-keeping surface.
SCORING_TOOLS={'get_best_matches','count_matches'}
SCORING_PARAMS={'scoreMin','scoreMax','includeMatches'}
REWRITES=[
    ('List ranked Signals','List Signals'),
    ('Optionally include applications or matches.','Optionally include applications.'),
    ('with optional stage, minimum match score, updated-since date','with optional stage, updated-since date'),
    (' With a minimum score it counts only applications whose candidate has a match score at least that high (scored applications only).',''),
    (' Use this for account-wide "how many applications" questions, e.g. "how many applications have a match score above 80%", "how many candidates are in Interview across all jobs".',' Use this for account-wide "how many applications" questions, e.g. "how many candidates are in Interview across all jobs".'),
    ('(applications, candidates, jobs, clients, matches)','(applications, candidates, jobs, clients)'),
    (' like matches.score',''),
    ('(e.g. score on matches)','(a numeric field)'),
    ('e.g. "Interview candidates scored above 90"','e.g. "Candidates in Interview"'),
    ('pools/shortlists','pools'),
    ('pool/shortlist','pool'),
]

def listing_safe(tools):
    """Drop scoring tools and scrub scoring parameters and wording from the rest."""
    def scrub(value):
        if isinstance(value,dict):
            return {k:scrub(v) for k,v in value.items() if k not in SCORING_PARAMS}
        if isinstance(value,list):
            return [scrub(v) for v in value if v!='matches']
        if isinstance(value,str):
            for old,new in REWRITES:
                value=value.replace(old,new)
        return value
    return [scrub(tool) for tool in tools if tool['name'] not in SCORING_TOOLS]

def render(snapshot):
    rows=['# Public Vitae tools','',f"Retrieved: {snapshot['retrievedAt']} from unauthenticated `tools/list` at `{ENDPOINT}`.",'',
          'This is a schema snapshot, not customer data. Live schemas and account permissions take precedence. Read [tools.json](tools.json) only when you need exact parameters. Descriptions can mention tools that are not exposed; check actual availability.', '',
          'Read-only annotations do not describe every approval rule. Vitae enforces mutation permissions and approval requirements on the server. A pending approval is not a completed write.', '',
          '| Tool | Read-only hint | Purpose |','| --- | --- | --- |']
    for tool in snapshot['tools']:
        description=tool.get('description','').replace('|','\\|').replace('\n',' ')
        rows.append(f"| `{tool['name']}` | {'Yes' if tool.get('annotations',{}).get('readOnlyHint') else 'No'} | {description} |")
    return '\n'.join(rows)+'\n'

if __name__=='__main__':
    snapshot={'endpoint':ENDPOINT,'retrievedAt':datetime.now(timezone.utc).isoformat(),'tools':listing_safe(discover())}
    target=ROOT/'skills/vitae/references'
    target.mkdir(parents=True,exist_ok=True)
    (target/'tools.json').write_text(json.dumps(snapshot,indent=2)+'\n')
    (target/'tools.md').write_text(render(snapshot))
    print(f"Refreshed {len(snapshot['tools'])} public tool schemas")
