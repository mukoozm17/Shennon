#!/usr/bin/env python3
"""Local Git assistance: no mandatory login, no workspace ACL, no automatic push."""
import argparse, json, subprocess, sys, re
from pathlib import Path
ZERO='0'*40
class Blocked(ValueError): pass

def run(root,*args,check=True):
    p=subprocess.run(['git','-C',str(root),*args],capture_output=True,text=True)
    if check and p.returncode: raise Blocked(p.stderr.strip() or 'git '+args[0]+' failed')
    return p

def val(root,*args): return run(root,*args).stdout.strip()
def root_at(path): return Path(val(path,'rev-parse','--show-toplevel')).resolve()
def load_policy(root):
    d=root/'access-control'
    def read(n): return json.loads((d/n).read_text())
    return read('participants.json')['participants'],read('policy.json'),read('git-policy.json')
def participant(people,name):
    return next((p for p in people if name in (p['participant_id'],p['workspace'].rstrip('/'))),None)
def context(root,people,cwd=None):
    # Workspace is a convenience, never an authentication decision.
    cwd=Path(cwd or Path.cwd()).resolve()
    if cwd.is_relative_to(root):
        parts=cwd.relative_to(root).parts
        if parts:
            p=participant(people,parts[0])
            if p: return p
    name=run(root,'config','--local','--get','git-assistant.participant',check=False).stdout.strip()
    return participant(people,name)
def ancestor(root,a,b):
    p=run(root,'merge-base','--is-ancestor',a,b,check=False)
    if p.returncode not in (0,1): raise Blocked('Cannot compare Git history; fetch first')
    return p.returncode==0
def paths(root,*args):
    return [x for x in run(root,'diff','--no-renames','--name-only','-z',*args).stdout.split('\0') if x]
def warnings(paths,person):
    if not person or person.get('role')=='administrator': return []
    return ['Review shared/other workspace: '+p for p in paths if not p.startswith(person['workspace'])]
def check_index(root,person=None,gp=None):
    if val(root,'ls-files','-u'): raise Blocked('Unresolved Git conflict')
    return paths(root,'--cached')
def check_push(root,remote,lines,person=None,gp=None,identity=False):
    changes=[]
    for line in lines:
        fields=line.split()
        if len(fields)!=4: raise Blocked('Malformed Git pre-push input')
        local_ref,new,ref,old=fields
        if ref.startswith('refs/heads/'):
            if new==ZERO and ref=='refs/heads/main': raise Blocked('Do not delete shared main')
            if new!=ZERO and old!=ZERO and not ancestor(root,old,new): raise Blocked('Non-fast-forward push: sync instead of force')
        changes.append(ref)
    return {'refs':changes,'note':'nothing to push' if not changes else 'Git authentication is handled by Git'}
def snapshot(root,gp):
    branch=val(root,'branch','--show-current'); head=val(root,'rev-parse','HEAD')
    tracking='refs/remotes/'+gp.get('remote','origin')+'/'+branch
    r=run(root,'rev-parse','--verify',tracking,check=False)
    remote=r.stdout.strip() if r.returncode==0 else None
    ahead=behind=None; relation='NO_TRACKING'
    if remote:
        ahead,behind=map(int,val(root,'rev-list','--left-right','--count',head+'...'+remote).split())
        relation='DIVERGED' if ahead and behind else 'AHEAD' if ahead else 'BEHIND' if behind else 'EQUAL'
    active=[]
    for marker in ('MERGE_HEAD','CHERRY_PICK_HEAD','REVERT_HEAD','rebase-merge','rebase-apply','sequencer'):
        p=Path(val(root,'rev-parse','--git-path',marker)); p=p if p.is_absolute() else root/p
        if p.exists(): active.append(marker)
    status=val(root,'status','--porcelain=v1','--untracked-files=all')
    return dict(branch=branch,head=head,remote_tracking_sha=remote,relation=relation,ahead=ahead,behind=behind,dirty=bool(status),in_progress=active,status=status.splitlines())
def plan_sync(root,person,gp):
    s=snapshot(root,gp); action='NONE'
    if s['in_progress']: action='STOP_UNFINISHED_OPERATION'
    elif s['branch']!=gp.get('main_branch','main'): action='STOP_NON_MAIN'
    elif s['relation'] in ('BEHIND','DIVERGED') and s['dirty']: action='STOP_PRESERVE_WORK'
    elif s['relation']=='BEHIND': action='FAST_FORWARD'
    elif s['relation']=='DIVERGED':
        base=val(root,'merge-base',s['head'],s['remote_tracking_sha'])
        own=paths(root,base,s['head']); other=paths(root,base,s['remote_tracking_sha'])
        s['local_paths']=own; s['incoming_paths']=other; s['overlap']=sorted(set(own)&set(other))
        action='STOP_OVERLAP_REVIEW' if s['overlap'] else 'MERGE_DISJOINT'
    elif s['relation']=='NO_TRACKING': action='STOP_NO_TRACKING'
    elif s['relation']=='AHEAD': action='LOCAL_COMMITS_NOT_SENT'
    s['action']=action; return s

def sync(root,person,gp):
    remote=gp.get('remote','origin'); run(root,'fetch',remote)
    s=plan_sync(root,person,gp); action=s['action']
    if action.startswith('STOP'): raise Blocked(action+'; existing work preserved. '+json.dumps(s,ensure_ascii=False))
    if action=='FAST_FORWARD': run(root,'merge','--ff-only',s['remote_tracking_sha'])
    elif action=='MERGE_DISJOINT':
        # Explicit invocation of sync authorizes a merge, not a push. Git stops on conflict.
        run(root,'merge','--no-ff','--no-edit',s['remote_tracking_sha'])
    return {'action':action,'state':snapshot(root,gp)}
def main():
    p=argparse.ArgumentParser();p.add_argument('--repo',default='.');p.add_argument('--policy-root');sub=p.add_subparsers(dest='op',required=True)
    for name in ('status','identity','check-commit','plan-sync','sync','check-config','check-remote'): sub.add_parser(name)
    b=sub.add_parser('bind');b.add_argument('--participant',required=True)
    x=sub.add_parser('check-paths');x.add_argument('paths',nargs='+')
    x=sub.add_parser('check-push');x.add_argument('--remote',required=True)
    x=sub.add_parser('audit-range');x.add_argument('--actor',required=True);x.add_argument('--old',required=True);x.add_argument('--new',required=True)
    a=p.parse_args()
    try:
        root=root_at(a.repo)
        # Ordinary Git hooks never depend on account/registry/SSH availability.
        if a.op=='check-push': result=check_push(root,a.remote,[x for x in sys.stdin.read().splitlines() if x.strip()])
        elif a.op=='check-commit': result={'paths':check_index(root)}
        else:
            people,policy,gp=load_policy(Path(a.policy_root).resolve() if a.policy_root else root)
            person=context(root,people)
            if a.op=='identity': result={'workspace':person['workspace'] if person else None,'participant':person['participant_id'] if person else None,'note':'Optional working context; not authentication'}
            elif a.op=='bind':
                person=participant(people,a.participant)
                if not person: raise Blocked('Unknown participant; select a folder or check the registry')
                run(root,'config','--local','--replace-all','git-assistant.participant',person['participant_id']);result={'participant':person['participant_id'],'note':'Saved preference; SSH not required'}
            elif a.op=='status': result=snapshot(root,gp)
            elif a.op=='plan-sync': result=plan_sync(root,person,gp)
            elif a.op=='sync': result=sync(root,person,gp)
            elif a.op=='check-paths': result={'paths':a.paths,'warnings':warnings(a.paths,person)}
            elif a.op=='check-remote': result={'remote':gp.get('remote','origin'),'url':val(root,'remote','get-url',gp.get('remote','origin'))}
            elif a.op=='audit-range':
                changed=paths(root,a.old,a.new); who=next((e for e in people if e.get('github_login','').lower()==a.actor.lower()),None)
                result={'paths':changed,'warnings':warnings(changed,who),'actor':a.actor}
            elif a.op=='check-config':
                result={'participants':len(people),'warnings':['Missing workspace: '+e['workspace'] for e in people if not (root/e['workspace']).is_dir()]}
        print(json.dumps({'status':'PASS','result':result},ensure_ascii=False,indent=2));return 0
    except (OSError,ValueError,KeyError,subprocess.SubprocessError) as e:
        print(json.dumps({'status':'BLOCKED','reason':str(e)},ensure_ascii=False),file=sys.stderr);return 1
if __name__=='__main__':sys.exit(main())
