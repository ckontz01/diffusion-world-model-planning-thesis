"""One exact include-chain follow-up; source bytes only, no MuJoCo import."""
import base64,json
from read_binding_metadata import remote,SOURCE,SITE
from v2_ops import put
if __name__=='__main__':
    d=remote('V2STATEAPI001',SOURCE,{'paths':[SITE+'/mujoco/include/mujoco/mjtype.h',SITE+'/mujoco/include/mujoco/mujoco.h']})
    for r in d.get('files',[]):
        b=base64.b64decode(r.pop('base64'));name='source-evidence/'+r['sha256']+'.txt';put(name,b);r['saved']=name
    put('STATE-API-SOURCES.json',d)
    for r in d.get('files',[]):
        b=base64.b64decode(b'') if False else None
        from v2_ops import ROOT
        lines=(ROOT/r['saved']).read_text().splitlines()
        for i,line in enumerate(lines):
            if any(s in line for s in ('mjSTATE_INTEGRATION','mjSTATE_FULLPHYSICS','mjSTATE_USER','mjSTATE_PHYSICS','mj_getState','mj_stateSize','mj_resetData(')):
                print(r['path'],i+1, '\n'.join(lines[max(0,i-3):i+4]))
    print(json.dumps({'files':[{k:v for k,v in r.items() if k!='saved'} for r in d.get('files',[])],'errors':d.get('errors',[])}))
