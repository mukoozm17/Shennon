#!/usr/bin/env python3
"""Project-configured Git safety checks. No automatic commit/push, no destructive recovery."""
import argparse
import json
import os
import re
import subprocess
import sys
from pathlib import Path

ZERO = '0' * 40
SHA = re.compile(r'[0-9a-f]{40}')
LOGIN = re.compile(r'[A-Za-z0-9](?:[A-Za-z0-9-]{0,37}[A-Za-z0-9])?')
SENSITIVE = re.compile(rb'-----BEGIN (?:[A-Z ]+ )?PRIVATE KEY-----|\bgh[pousr]_[A-Za-z0-9_]{25,}\b|\bgithub_pat_[A-Za-z0-9_]{30,}\b|\bsk-(?:proj-)?[A-Za-z0-9_-]{24,}\b|\bAKIA[A-Z0-9]{16}\b')
class Blocked(ValueError): pass

def run(root, *args, check=True, timeout=60, input=None):
    p = subprocess.run(['git','-C',str(root),'--no-replace-objects','--literal-pathspecs',*args], input=input, capture_output=True, timeout=timeout)
    if check and p.returncode:
        # Do not echo arbitrary Git output: it may contain private URLs or secrets.
        raise Blocked(f'git {args[0]} failed (exit {p.returncode})')
    return p

def git(root,*args): return run(root,*args).stdout

def val(root,*args): return git(root,*args).decode('utf-8').strip()

def root_at(path): return Path(val(path,'rev-parse','--show-toplevel')).resolve()

def load_policy(path):
    directory = path/'access-control'
    for p in [directory, directory/'participants.json', directory/'policy.json', directory/'git-policy.json']:
        if p.is_symlink(): raise Blocked('policy symlink')
    people=json.loads((directory/'participants.json').read_text())['participants']
    policy=json.loads((directory/'policy.json').read_text())
    gp=json.loads((directory/'git-policy.json').read_text())
    if policy.get('default_deny') is not True or policy.get('student_write')!='own-workspace' or policy.get('administrator_write')!='explicit-authorized-scope' or gp.get('force_push') is not False:
        raise Blocked('unsupported access policy; administrator review required')
    ids, work, logins=set(),set(),set()
    for e in people:
        name=e['participant_id']; w=e['workspace']; login=e.get('github_login')
        if not re.fullmatch(r'[A-Za-z0-9_-]+',name) or name in ids or not re.fullmatch(r'[A-Za-z0-9_-]+/',w) or w in work: raise Blocked('invalid participant registry')
        if e['role'] not in ('student','administrator'): raise Blocked('invalid participant role')
        if login is not None:
            if not LOGIN.fullmatch(login) or login.lower() in logins: raise Blocked('invalid/duplicate GitHub login')
            logins.add(login.lower())
        ids.add(name);work.add(w)
    return people,policy,gp

def participant(people,name):
    e=next((e for e in people if e['participant_id']==name),None)
    if not e or not e.get('github_login'): raise Blocked('participant not bound to a verified-format GitHub login; ask administrator')
    return e

def actor(people,login):
    e=next((e for e in people if e.get('github_login') and e['github_login'].lower()==login.lower()),None)
    if not e: raise Blocked('GitHub actor not in participant registry')
    return e

def bound(root,people):
    p=run(root,'config','--local','--get-all','git-assistant.participant',check=False)
    names=p.stdout.decode().splitlines()
    if p.returncode or len(names)!=1: raise Blocked('no unique local participant binding; run bind')
    return participant(people,names[0])

def check_remote(root,gp,remote):
    if remote!=gp['remote']: raise Blocked('unexpected remote')
    for opt in ([],['--push']):
        urls=val(root,'remote','get-url',*opt,'--all',remote).splitlines()
        if len(urls)!=1 or urls[0] not in gp['allowed_ssh_urls']: raise Blocked('remote URL not approved (SSH required)')
    # Also prevent a configured fetch refspec from silently redirecting the integration branch.
    refspecs=val(root,'config','--get-all','remote.'+remote+'.fetch').splitlines()
    branch=gp['main_branch']; standard='+refs/heads/*:refs/remotes/'+remote+'/*'; exact='+refs/heads/'+branch+':refs/remotes/'+remote+'/'+branch
    if refspecs not in ([standard],[exact]): raise Blocked('unexpected fetch refspec')
    url=val(root,'remote','get-url','--push',remote)
    m=re.fullmatch(r'git@([A-Za-z0-9.-]+):[^\s]+',url) or re.fullmatch(r'ssh://git@([A-Za-z0-9.-]+)/[^\s]+',url)
    if not m: raise Blocked('unsupported SSH URL')
    return m[1]

def ssh_identity(root,gp,remote):
    host=check_remote(root,gp,remote)
    # Local binding is advisory; reject custom Git SSH command overrides rather than claim identity.
    if any(os.environ.get(k) for k in ('GIT_SSH','GIT_SSH_COMMAND','GIT_CONFIG_COUNT','GIT_CONFIG_PARAMETERS')) or run(root,'config','--get','core.sshCommand',check=False).returncode==0:
        raise Blocked('custom Git SSH/config override; identity cannot be verified')
    cfg=subprocess.run(['ssh','-G','-o','BatchMode=yes','git@'+host],capture_output=True,text=True,timeout=15)
    if cfg.returncode or not re.search(r'^hostname github\.com$',cfg.stdout,re.M) or not re.search(r'^user git$',cfg.stdout,re.M): raise Blocked('SSH alias does not resolve to github.com/git')
    p=subprocess.run(['ssh','-T','-o','BatchMode=yes','-o','StrictHostKeyChecking=yes','git@'+host],capture_output=True,text=True,timeout=20)
    # GitHub successful shell-less authentication returns 1.
    m=re.search(r"Hi ([A-Za-z0-9-]+)! You've successfully authenticated",p.stdout+'\n'+p.stderr)
    if p.returncode not in (0,1) or not m: raise Blocked('GitHub SSH authentication not confirmed; do not alter credentials automatically')
    return m[1]

def validate_paths(paths,person):
    for path in paths:
        if not path or path.startswith('/') or '\\' in path or any(ord(c)<32 or ord(c)==127 for c in path) or any(x in ('','.','..','.git') for x in path.split('/')):
            raise Blocked('unsafe or unsupported Git path')
        if person['role']!='administrator' and not path.startswith(person['workspace']):
            raise Blocked(f'path outside workspace: {path}')

def validate_real_paths(root,paths,person):
    validate_paths(paths,person)
    for path in paths:
        target=root/path
        if any(p.is_symlink() for p in [target,*target.parents] if p==root or root in p.parents): raise Blocked('symlink in working path: '+path)
        if not target.resolve().is_relative_to(root.resolve()): raise Blocked('working path escaped repository')

def names(raw): return [x.decode('utf-8') for x in raw.split(b'\0') if x]

def diff_paths(root,old,new): return names(git(root,'diff','--no-ext-diff','--no-textconv','--no-renames','--name-only','-z',old,new,'--'))

def check_blob(root,tree,path,limit):
    # Read the actual Git tree/index snapshot, never the mutable working file.
    data=git(root,'ls-tree','-z',tree,'--',path)
    if not data: return  # deletion
    records=data.rstrip(b'\0').split(b'\0')
    if len(records)!=1: raise Blocked('ambiguous tree entry')
    meta, actual=records[0].split(b'\t',1);mode,typ,oid=meta.decode().split()
    if actual.decode()!=path or typ!='blob' or mode not in ('100644','100755'): raise Blocked(f'unsupported symlink/submodule/type: {path}')
    low=Path(path).name.lower()
    if (low=='.env' or low.startswith('.env.') and low not in ('.env.example','.env.sample','.env.template') or low in ('id_rsa','id_ed25519','id_ecdsa','auth.json','credentials.json') or Path(low).suffix in ('.pem','.p12','.pfx','.key')):
        raise Blocked(f'potential secret file: {path}')
    size=int(val(root,'cat-file','-s',oid))
    if size>limit: raise Blocked(f'file exceeds automatic scan limit: {path}')
    content=git(root,'cat-file','blob',oid)
    if SENSITIVE.search(content): raise Blocked(f'potential secret pattern: {path}')

def check_delta(root,old,new,person,gp):
    paths=diff_paths(root,old,new);validate_paths(paths,person)
    for path in paths: check_blob(root,new,path,gp['max_blob_bytes'])
    return paths

def commit_sha(root,ref):
    if not SHA.fullmatch(ref): raise Blocked('expected full Git SHA')
    if val(root,'cat-file','-t',ref)!='commit': raise Blocked('object is not a commit')
    return ref

def ancestor(root,a,b):
    p=run(root,'merge-base','--is-ancestor',a,b,check=False)
    if p.returncode not in (0,1): raise Blocked('cannot determine ancestry')
    return p.returncode==0

def check_range(root,old,new,person,gp):
    commit_sha(root,old);commit_sha(root,new)
    if not ancestor(root,old,new): raise Blocked('non-fast-forward / rewritten history')
    commits=val(root,'rev-list','--max-count='+str(gp['max_commits']+1),old+'..'+new).splitlines()
    if len(commits)>gp['max_commits']: raise Blocked('too many outgoing commits; administrator review required')
    for c in commits:
        parents=val(root,'rev-list','--parents','-n','1',c).split()[1:]
        if len(parents)==1: base=parents[0]
        elif len(parents)==2:
            incoming=[p for p in parents if ancestor(root,p,old)]
            if not incoming: raise Blocked('merge has no parent in trusted baseline')
            # Check against incoming remote parent, not the local parent containing colleagues' updates.
            base=incoming[-1]
        else: raise Blocked('root/octopus commit in outgoing history')
        check_delta(root,base,c,person,gp)
    paths=check_delta(root,old,new,person,gp)
    return {'commits':len(commits),'paths':paths,'old':old,'new':new}

def ref_allowed(ref,person,gp):
    if ref=='refs/heads/'+gp['main_branch']: return True
    if not ref.startswith('refs/heads/'): return False
    branch=ref.removeprefix('refs/heads/')
    if person['role']=='administrator': return any(branch.startswith(x) for x in gp['admin_branch_prefixes'])
    return branch.startswith('student/'+person['participant_id']+'/')

def check_push(root,remote,lines,person,gp,identity=True):
    check_remote(root,gp,remote)
    if identity and ssh_identity(root,gp,remote).lower()!=person['github_login'].lower(): raise Blocked('SSH actor differs from local binding')
    if not lines:
        return {'commits': 0, 'paths': [], 'note': 'nothing to push'}
    if len(lines)!=1: raise Blocked('one explicit branch update required')
    local_ref,new,remote_ref,old=lines[0].split()
    if not ref_allowed(remote_ref,person,gp) or local_ref!=remote_ref or new==ZERO: raise Blocked('forbidden ref, delete, or cross-branch push')
    if old==ZERO:
        if remote_ref=='refs/heads/'+gp['main_branch']: raise Blocked('initial main creation requires administrator setup outside student workflow')
        old=val(root,'rev-parse','refs/remotes/'+remote+'/'+gp['main_branch'])
    return check_range(root,old,new,person,gp)

def check_index(root,person,gp):
    head=val(root,'rev-parse','HEAD')
    if git(root,'ls-files','-u','-z'): raise Blocked('unresolved merge conflict')
    tree=val(root,'write-tree')  # writes a Git tree object, does not stage/edit worktree
    merge=run(root,'rev-parse','--verify','MERGE_HEAD',check=False)
    if merge.returncode==0:
        base=merge.stdout.decode().strip(); expected=val(root,'rev-parse','refs/remotes/'+gp['remote']+'/'+gp['main_branch'])
        if base!=expected or ancestor(root,base,head) or ancestor(root,head,base): raise Blocked('unsupported merge; expected divergent remote main')
        common=val(root,'merge-base',head,base)
        check_range(root,common,head,person,gp)
        return check_delta(root,base,tree,person,gp)
    return check_delta(root,head,tree,person,gp)

def snapshot(root,gp):
    branch=val(root,'branch','--show-current')
    if not branch: raise Blocked('detached HEAD')
    head=val(root,'rev-parse','HEAD')
    status=git(root,'status','--porcelain=v1','-z','--untracked-files=all')
    remote_ref='refs/remotes/'+gp['remote']+'/'+branch
    p=run(root,'rev-parse','--verify',remote_ref,check=False)
    if p.returncode: relation='NO_TRACKING';ahead=behind=None;remote=None
    else:
        remote=p.stdout.decode().strip();a,b=val(root,'rev-list','--left-right','--count',head+'...'+remote).split();ahead,behind=int(a),int(b)
        relation='DIVERGED' if ahead and behind else 'AHEAD' if ahead else 'BEHIND' if behind else 'EQUAL'
    active=[]
    for marker in ('MERGE_HEAD','CHERRY_PICK_HEAD','REVERT_HEAD','rebase-merge','rebase-apply','sequencer'):
        p=Path(val(root,'rev-parse','--git-path',marker));p=p if p.is_absolute() else root/p
        if p.exists(): active.append(marker)
    return {'branch':branch,'head':head,'remote_tracking_sha':remote,'relation':relation,'ahead':ahead,'behind':behind,'dirty':bool(status),'in_progress':active,'status':status.decode('utf-8').split('\0')[:-1],'note':'remote-tracking snapshot only; fetch first for current remote state'}

def plan_sync(root,person,gp):
    s=snapshot(root,gp);action='NONE'
    if s['in_progress'] or s['dirty']: action='STOP_PRESERVE_WORK'
    elif s['branch']!=gp['main_branch']: action='STOP_NON_MAIN_USE_BRANCH_WORKFLOW'
    elif s['relation']=='BEHIND': action='FAST_FORWARD'
    elif s['relation']=='DIVERGED':
        base=val(root,'merge-base',s['head'],s['remote_tracking_sha'])
        own=check_range(root,base,s['head'],person,gp)['paths']
        other=diff_paths(root,base,s['remote_tracking_sha'])
        action='STOP_OVERLAP_REVIEW' if set(own)&set(other) else 'MERGE_AFTER_EXPLICIT_CONFIRMATION'
    elif s['relation']=='NO_TRACKING': action='STOP_FETCH_OR_CONFIGURE'
    elif s['relation']=='AHEAD': action='LOCAL_COMMITS_NOT_SENT'
    s['action']=action;return s

def main():
    p=argparse.ArgumentParser();p.add_argument('--repo',default='.');p.add_argument('--policy-root');sub=p.add_subparsers(dest='op',required=True)
    for name in ('status','identity','check-commit','plan-sync','check-config','check-remote'): sub.add_parser(name)
    b=sub.add_parser('bind');b.add_argument('--participant',required=True)
    x=sub.add_parser('check-paths');x.add_argument('paths',nargs='+')
    x=sub.add_parser('check-push');x.add_argument('--remote',required=True)
    x=sub.add_parser('audit-range');x.add_argument('--actor',required=True);x.add_argument('--old',required=True);x.add_argument('--new',required=True)
    a=p.parse_args()
    try:
        root=root_at(a.repo);policy_root=Path(a.policy_root).resolve() if a.policy_root else root
        people,pol,gp=load_policy(policy_root)
        if a.op=='audit-range': result=check_range(root,a.old,a.new,actor(people,a.actor),gp)
        elif a.op=='check-config':
            for e in people:
                if not (root/e['workspace']).is_dir() or (root/e['workspace']).is_symlink(): raise Blocked('missing/unsafe workspace: '+e['workspace'])
            c=pol['consistency']; owners=(root/c['owners_file']).read_text().splitlines()
            rules={line.split()[0]:line.split()[1:] for line in owners if line.strip() and not line.lstrip().startswith('#') and len(line.split())>=2}
            admins=[e for e in people if e['role']=='administrator' and e.get('github_login')]
            if len(admins)!=1: raise Blocked('expected one administrator for project consistency check')
            admin=admins[0]['github_login']; instructions=(root/c['instructions_file']).read_text()
            for e in people:
                expected='@'+(e.get('github_login') or admin)
                if rules.get('/'+e['workspace'])!=[expected] or e['workspace'] not in instructions: raise Blocked('AGENTS/CODEOWNERS mismatch: '+e['workspace'])
            for path in c['admin_owner_patterns']:
                if rules.get(path)!=['@'+admin]: raise Blocked('CODEOWNERS infrastructure mismatch: '+path)
            for d in (root/c['skill_root']).iterdir():
                if d.is_dir() and (d/'SKILL.md').exists() and any(not (d/n).is_file() for n in ('README.md','CHANGELOG.md')): raise Blocked('missing skill documentation: '+d.name)
            result={'participants':len(people),'unresolved':[e['participant_id'] for e in people if not e.get('github_login')],'note':'Consistency check, not GitHub access verification'}
        elif a.op=='bind':
            e=participant(people,a.participant)
            if ssh_identity(root,gp,gp['remote']).lower()!=e['github_login'].lower(): raise Blocked('SSH identity mismatch')
            run(root,'config','--local','git-assistant.participant',e['participant_id']);result={'participant':e['participant_id'],'identity':'SSH verified at binding time; local config is not ACL'}
        elif a.op=='status': result=snapshot(root,gp)
        elif a.op=='check-remote': result={'ssh_host':check_remote(root,gp,gp['remote'])}
        else:
            e=bound(root,people)
            if a.op=='identity': result={'participant':e['participant_id'],'workspace':e['workspace'],'role':e['role'],'profiles':e['profiles'],'interaction_mode':e['interaction_mode'],'identity':'local binding, not server ACL'}
            elif a.op=='check-paths': validate_real_paths(root,a.paths,e);result={'paths':a.paths}
            elif a.op=='check-commit': result={'paths':check_index(root,e,gp)}
            elif a.op=='check-push': result=check_push(root,a.remote,[x for x in sys.stdin.read().splitlines() if x.strip()],e,gp)
            elif a.op=='plan-sync': result=plan_sync(root,e,gp)
        print(json.dumps({'status':'PASS','result':result},ensure_ascii=False,indent=2));return 0
    except (ValueError,KeyError,TypeError,OSError,subprocess.SubprocessError) as e:
        print(json.dumps({'status':'BLOCKED','reason':str(e)},ensure_ascii=False),file=sys.stderr);return 1
if __name__=='__main__': sys.exit(main())
