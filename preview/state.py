"""Persistent simulated UCI. No shell commands, network apply or router access."""
from copy import deepcopy
from pathlib import Path
from threading import RLock
import json,os

class State:
    def __init__(self, defaults, path):
        self.defaults=deepcopy(defaults); self.path=Path(path); self.lock=RLock()
        saved=json.loads(self.path.read_text()) if self.path.exists() else {}
        self.applied=saved.get('applied',deepcopy(defaults))
        self.values=saved.get('values',deepcopy(self.applied));self.changes=saved.get('changes',{})
    def persist(self):
        self.path.parent.mkdir(parents=True,exist_ok=True)
        tmp=self.path.with_suffix('.tmp')
        fd=os.open(tmp,os.O_WRONLY|os.O_CREAT|os.O_TRUNC,0o600)
        with os.fdopen(fd,'w') as f:json.dump({'applied':self.applied,'values':self.values,'changes':self.changes},f)
        tmp.replace(self.path)
    def reset(self):
        with self.lock:
            self.applied=deepcopy(self.defaults);self.values=deepcopy(self.defaults);self.changes={};self.persist()
    def apply(self):
        with self.lock:self.applied=deepcopy(self.values);self.changes={};self.persist()
    def revert(self,config=None):
        with self.lock:
            for c in [config] if config else list(self.values):
                self.values[c]=deepcopy(self.applied.get(c,{}));self.changes.pop(c,None)
            self.persist()
    def rpc(self,method,args):
        with self.lock:
            c=args.get('config')
            if method=='configs':return {'configs':list(self.values)}
            if method=='changes':return {'changes':deepcopy(self.changes)}
            if method=='apply':self.apply();return {}
            if method=='confirm':return {}
            if c not in self.values:raise KeyError(c)
            sections=self.values[c];sid=args.get('section')
            if method=='get':
                if sid:
                    section=sections[sid]
                    return {'value':deepcopy(section[args['option']])} if args.get('option') else {'values':deepcopy(section)}
                return {'values':deepcopy({k:v for k,v in sections.items() if not args.get('type') or v['.type']==args['type']})}
            changes=self.changes.setdefault(c,[])
            if method=='set':
                for k,v in args.get('values',{}).items():
                    if k.startswith('.'):raise ValueError('metadata is read only')
                    sections[sid][k]=deepcopy(v);changes.append(['set',sid,k,v])
            elif method=='add':
                sid=args.get('name') or 'sim%06d'%(len(sections)+1)
                if sid in sections:raise ValueError('section exists')
                sections[sid]={'.type':args['type'],'.name':sid,'.index':len(sections),'.anonymous':not bool(args.get('name')),**args.get('values',{})}
                changes.append(['add',sid,args['type']]);self.persist();return {'section':sid}
            elif method=='delete':
                if args.get('options'):
                    for opt in args['options']:sections[sid].pop(opt,None);changes.append(['remove',sid,opt])
                else:sections.pop(sid,None);changes.append(['remove',sid])
            elif method=='order':
                for index,s in enumerate(args['sections']):sections[s]['.index']=index
                changes.append(['order',*args['sections']])
            elif method=='revert':self.revert(c);return {}
            elif method=='commit':self.applied[c]=deepcopy(sections);self.changes.pop(c,None)
            else:raise ValueError('Unsupported simulator operation')
            self.persist();return {}
