#!/usr/bin/env python3
"""Deterministic helpers. No network or writes to the researched source."""
import argparse
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
# Participant registry is shared with Git Assistant. No independent workspace list.
import importlib.util
_guard_spec = importlib.util.spec_from_file_location('git_assistant_guard', ROOT/'.agents/skills/git-assistant/scripts/git_guard.py')
_guard = importlib.util.module_from_spec(_guard_spec)
_guard_spec.loader.exec_module(_guard)
_PEOPLE, _ACCESS_POLICY, _GIT_POLICY = _guard.load_policy(ROOT)
_WORKSPACES = {p['participant_id']: p['workspace'] for p in _PEOPLE}
USERS = set(_WORKSPACES)
TYPES = {'systems', 'components', 'interfaces', 'data', 'integrations', 'processes', 'concepts', 'technologies', 'decisions', 'constraints', 'analyses', 'questions', 'architecture'}
STATES = {'VERIFIED', 'INFERRED', 'HYPOTHESIS', 'UNKNOWN', 'CONFLICT', 'STALE'}
SHA = re.compile(r'[0-9a-f]{40}')
ID = re.compile(r'[A-Za-z0-9][A-Za-z0-9_-]*')
FACT = re.compile(r'^- (C-[A-Za-z0-9_-]+)\s*\|\s*([A-Z]+)\s*\|\s*([^|]+)\s*\|\s*([^|]+?)\s*$')
CITE = re.compile(r'(S-[A-Za-z0-9_-]+):(\d+)-(\d+)')
CID = re.compile(r'(?<![\w-])C-[A-Za-z0-9_-]+(?![\w-])')
LINK = re.compile(r'(?<!!)\[[^\]]+\]\(([^)\s]+)\)')
STARTER = {'wiki/index.md': '# Индекс Wiki\n\nИсследование ещё не начато.', 'wiki/log.md': '# Журнал операций\n\nСтартовая структура.', 'wiki/sources.json': '{"sources": []}', 'raw/README.md': '# Внешние источники\nНе копировать Git-код и закрытые материалы.', 'docs/README.md': '# Документация\nПока нет выпусков.', 'reports/README.md': '# Отчёты\nПока нет результатов ревью.'}
CATEGORIES = {'systems':'overview','architecture':'architecture','components':'components','interfaces':'interfaces','data':'data','integrations':'integrations','processes':'processes','concepts':'glossary','technologies':'technologies','decisions':'decisions','constraints':'constraints','analyses':'analyses','questions':'questions'}


def inside(root, rel):
    rel = Path(rel)
    if rel.is_absolute() or '..' in rel.parts:
        raise ValueError(f'unsafe path: {rel}')
    path = root / rel
    if any(p.is_symlink() for p in [path, *path.parents] if p == root or root in p.parents):
        raise ValueError(f'symlink: {path}')
    if not path.resolve().is_relative_to(root.resolve()):
        raise ValueError(f'path escape: {path}')
    return path


def workspace(name):
    if name not in USERS:
        raise ValueError('unknown workspace')
    user = inside(ROOT, _WORKSPACES[name])
    if not user.is_dir():
        raise ValueError('workspace does not exist')
    return inside(user, 'LLM-wiki')


def bootstrap(root):
    for name, text in STARTER.items():
        p = inside(root, name)
        p.parent.mkdir(parents=True, exist_ok=True)
        if not p.exists():
            with p.open('x', encoding='utf-8') as f:
                f.write(text+'\n')


def git(root, *args):
    return subprocess.run(['git', '-C', str(root), *args], check=True, capture_output=True, timeout=30).stdout


def commit_sha(root, ref):
    if not SHA.fullmatch(ref):
        raise ValueError('full 40-character Git commit SHA required')
    git(root, 'cat-file', '-e', ref+'^{commit}')
    return ref


def source_text(root, commit, path):
    commit_sha(root, commit)
    spec = commit+':'+path
    if git(root, 'cat-file', '-t', spec).strip() != b'blob':
        raise ValueError('not a Git blob')
    return git(root, 'show', spec).decode('utf-8')


def discover(root, commit):
    commit_sha(root, commit)
    rows=[]
    for rec in git(root, 'ls-tree', '-r', '-l', '-z', commit).split(b'\0'):
        if not rec:
            continue
        meta, path = rec.decode('utf-8').split('\t',1)
        mode, typ, oid, size = meta.split()
        if typ != 'blob':
            continue
        p = Path(path); low = p.name.lower()
        kind = 'candidate'
        if low.startswith('readme') or p.suffix.lower() in {'.md','.rst'}: kind='documentation'
        elif p.suffix.lower()=='.sql' or 'migration' in path.lower(): kind='data'
        elif 'test' in path.lower(): kind='test'
        elif low in {'dockerfile','docker-compose.yml','compose.yml','package.json','pom.xml','pyproject.toml','go.mod','build.gradle'}: kind='configuration'
        rows.append({'path':path,'bytes':int(size),'blob':oid,'kind':kind,'mode':mode})
    return {'commit':commit,'files':rows,'note':'Inventory only; categories are candidates, not confirmed facts.'}


def read_json(p):
    return json.loads(p.read_text(encoding='utf-8'))


def write_json(p, obj):
    p.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')


def registry(root):
    a = read_json(inside(root,'wiki/sources.json'))['sources']
    if not isinstance(a,list): raise ValueError('sources must be array')
    out={}
    for e in a:
        if not isinstance(e,dict): raise ValueError('source record must be object')
        sid, repo, sha, path=(e[k] for k in ('id','repo','commit','path'))
        if not all(isinstance(v,str) for v in (sid,repo,sha,path)): raise ValueError('source fields must be strings')
        if not re.fullmatch(r'S-[A-Za-z0-9_-]+',sid) or sid in out: raise ValueError(f'invalid/duplicate source: {sid}')
        if not repo.strip() or not SHA.fullmatch(sha): raise ValueError(f'invalid repo or commit: {sid}')
        if not path or path.startswith('/') or '..' in Path(path).parts or '\0' in path or '\n' in path: raise ValueError(f'invalid source path: {sid}')
        out[sid]=e
    return out


def markdown_lines(text):
    fence=None
    for line in text.splitlines():
        m=re.match(r'^ {0,3}(`{3,}|~{3,})(.*)$',line)
        if m:
            marker,rest=m.groups()
            if fence is None:
                fence=marker
                continue
            if marker[0]==fence[0] and len(marker)>=len(fence) and not rest.strip():
                fence=None
                continue
        if fence is None:
            yield line


def articles(root):
    folder=inside(root,'wiki')
    for p in sorted(folder.rglob('*.md')):
        rel=p.relative_to(root)
        inside(root,rel)
        if p.parent==folder and p.name in {'index.md','log.md'}: continue
        yield p


def lint(root, source_root=None, source_map=None):
    errors=[]; facts={}; sizes={}; objects=set()
    try:
        records=registry(root)
        folder=inside(root,'wiki')
        index=inside(root,'wiki/index.md').read_text(encoding='utf-8')
        inside(root,'wiki/log.md').read_text(encoding='utf-8')
    except (OSError,ValueError,KeyError,TypeError) as e:
        return [f'registry/index: {e}'],facts
    source_map=source_map or {}
    repos={e['repo'] for e in records.values()}
    if source_root is not None and len(repos)>1:
        errors.append('--source-root ambiguous for multiple repositories; use --source REPO=PATH')
        source_root=None
    for sid,e in records.items():
        try:
            checkout=source_map.get(e['repo'],source_root)
            if checkout is None: raise ValueError('missing checkout for '+e['repo'])
            sizes[sid]=len(source_text(checkout,e['commit'],e['path']).splitlines())
        except (OSError,ValueError,subprocess.SubprocessError) as exc:
            errors.append(f'{sid}: {exc}')
    try:
        for p in articles(root):
            rel=p.relative_to(folder)
            if len(rel.parts)!=2 or rel.parts[0] not in TYPES:
                errors.append(f'{rel}: invalid article type/location')
            text=p.read_text(encoding='utf-8')
            lines=list(markdown_lines(text))
            obj=[l.removeprefix('Object-ID: ').strip() for l in lines if l.startswith('Object-ID: ')]
            if len(obj)!=1 or not ID.fullmatch(obj[0]) or obj[0] in objects:
                errors.append(f'{rel}: missing/invalid/duplicate Object-ID')
            else: objects.add(obj[0])
            if rel.as_posix() not in LINK.findall(index): errors.append(f'{rel}: missing from index')
            count=0
            for line in lines:
                if not line.startswith('- C-'): continue
                m=FACT.fullmatch(line)
                if not m:
                    errors.append(f'{rel}: malformed claim'); continue
                cid,status,citations,desc=m.groups(); count+=1
                if cid in facts: errors.append(f'{cid}: duplicate claim')
                facts[cid]={'status':status,'citations':citations.strip(),'text':desc.strip(),'article':rel.as_posix()}
                if status not in STATES: errors.append(f'{cid}: invalid status')
                if citations.strip()=='-':
                    if status=='VERIFIED': errors.append(f'{cid}: VERIFIED without evidence')
                    continue
                for c in citations.split(','):
                    match=CITE.fullmatch(c.strip())
                    if not match: errors.append(f'{cid}: invalid citation {c}'); continue
                    sid,a,b=match.groups()
                    if sid not in sizes or not 1<=int(a)<=int(b)<=sizes.get(sid,0): errors.append(f'{cid}: unresolved evidence {c}')
            if not count: errors.append(f'{rel}: no claims')
        for p in sorted(folder.rglob('*.md')):
            inside(root,p.relative_to(root))
            for line in markdown_lines(p.read_text(encoding='utf-8')):
                for link in LINK.findall(line):
                    link=link.split('#',1)[0]
                    if not link or '://' in link or link.startswith('mailto:'): continue
                    target=(p.parent/link).resolve()
                    if not target.is_relative_to(root.resolve()) or not target.exists(): errors.append(f'{p.relative_to(root)}: broken/escaping link {link}')
    except (OSError,ValueError,TypeError) as e: errors.append(str(e))
    return errors,facts


def sha_file(p): return hashlib.sha256(p.read_bytes()).hexdigest()


def snapshot(root):
    folder=inside(root,'wiki')
    files=[inside(root,p.relative_to(root)) for p in folder.rglob('*.md') if p != folder/'log.md']+[inside(root,'wiki/sources.json')]
    entries={p.relative_to(root).as_posix():sha_file(p) for p in sorted(files)}
    return hashlib.sha256(json.dumps(entries,sort_keys=True).encode()).hexdigest()


def release_dir(root,release):
    if not isinstance(release,str) or not re.fullmatch(r'draft-[A-Za-z0-9_-]+',release): raise ValueError('only draft-* release names allowed')
    return inside(root,'docs/'+release)


def doc_entries(root,release,facts):
    dest=release_dir(root,release); entries=[]; total=0
    for p in sorted(dest.rglob('*')):
        inside(dest,p.relative_to(dest))
        if p.is_dir() or p.name=='manifest.json': continue
        if p.suffix not in {'.md','.puml'}: raise ValueError(f'unsupported output: {p.name}; retain text/PlantUML sources in release')
        rel=p.relative_to(dest).as_posix()
        # coverage lists non-verified claims, explicitly not published as facts.
        ids=[] if rel=='coverage.md' else sorted(set(CID.findall(p.read_text(encoding='utf-8'))))
        if not ids and rel not in {'coverage.md','README.md'}: raise ValueError(f'no claim IDs: {rel}')
        for cid in ids:
            if facts.get(cid,{}).get('status')!='VERIFIED': raise ValueError(f'{rel}: {cid} not VERIFIED')
        total+=len(ids); entries.append({'path':rel,'sha256':sha_file(p),'claims':ids})
    if not total: raise ValueError('no VERIFIED claims in release')
    if not any(e['path']=='coverage.md' for e in entries): raise ValueError('missing coverage.md')
    return entries


def manifest(root,release,source_root=None,source_map=None):
    errors,facts=lint(root,source_root,source_map)
    if errors: raise ValueError('\n'.join(errors))
    dest=release_dir(root,release)
    if not dest.is_dir(): raise ValueError('missing release directory')
    m={'release':release,'status':'DRAFT_READY_FOR_REVIEW','snapshot':snapshot(root),'files':doc_entries(root,release,facts)}
    write_json(inside(dest,'manifest.json'),m)
    return m


def publish(root,release,source_root=None,source_map=None):
    errors,facts=lint(root,source_root,source_map)
    if errors: raise ValueError('\n'.join(errors))
    if not any(f['status']=='VERIFIED' for f in facts.values()): raise ValueError('no VERIFIED claims; research required')
    dest=release_dir(root,release); dest.mkdir(parents=True,exist_ok=False)
    groups={}; gaps=[]
    for cid,f in sorted(facts.items()):
        if f['status']!='VERIFIED': gaps.append(f'- {cid} ({f["status"]}): {f["text"]}'); continue
        typ=f['article'].split('/')[0]; groups.setdefault(CATEGORIES[typ],[]).append(f'- {f["text"]} [{cid}; {f["citations"]}] — [Wiki](../../wiki/{f["article"]})')
    for name,rows in groups.items():
        (dest/(name+'.md')).write_text('# '+name+'\n\n'+'\n'.join(rows)+'\n',encoding='utf-8')
    missing=sorted(set(CATEGORIES.values())-groups.keys())
    (dest/'coverage.md').write_text('# Пробелы и полнота\n\n'+('\n'.join(gaps) or 'Нет зарегистрированных непроверенных фактов.')+'\n\nКатегории без опубликованных фактов: '+', '.join(missing)+'\n\nПолнота не доказана. Требуется независимое ревью.\n',encoding='utf-8')
    return manifest(root,release,source_root,source_map)


def publish_check(root,release,source_root=None,source_map=None):
    errors,facts=lint(root,source_root,source_map)
    if errors: return errors
    try:
        dest=release_dir(root,release); m=read_json(inside(dest,'manifest.json'))
        if m.get('release')!=release or m.get('status')!='DRAFT_READY_FOR_REVIEW': errors.append('invalid release/status')
        if m.get('snapshot')!=snapshot(root): errors.append('Wiki changed since draft')
        if m.get('files')!=doc_entries(root,release,facts): errors.append('manifest does not match current draft')
    except (OSError,ValueError,KeyError,TypeError) as e: errors.append(str(e))
    return errors


def impact(root,checkout,old,new):
    commit_sha(checkout,old); commit_sha(checkout,new)
    changed={p.decode('utf-8') for p in git(checkout,'diff','--no-renames','--name-only','-z',old,new).split(b'\0') if p}
    src=registry(root); affected={sid for sid,e in src.items() if e['commit']==old and e['path'] in changed}; claims=set()
    for p in articles(root):
        for line in markdown_lines(p.read_text(encoding='utf-8')):
            m=FACT.fullmatch(line)
            if m and any(c.split(':',1)[0].strip() in affected for c in m.group(3).split(',')): claims.add(m.group(1))
    outputs=[]
    for p in inside(root,'docs').glob('draft-*/manifest.json'):
        inside(root,p.relative_to(root)); m=read_json(p)
        for e in m['files']:
            if claims.intersection(e['claims']): outputs.append(f'{m["release"]}/{e["path"]}')
    return {'old':old,'new':new,'changed_paths':sorted(changed),'affected_sources':sorted(affected),'affected_claims':sorted(claims),'affected_documents':sorted(outputs),'note':'Direct matches only; inspect transitive dependencies and new paths. No files changed.'}


def main():
    p=argparse.ArgumentParser(); p.add_argument('operation',choices=['bootstrap','discover','lint','publish','manifest','publish-check','impact']); p.add_argument('--workspace',required=True,choices=sorted(USERS)); p.add_argument('--source-root',type=Path); p.add_argument('--source',action='append',default=[],metavar='REPO=PATH'); p.add_argument('--commit'); p.add_argument('--old'); p.add_argument('--new'); p.add_argument('--release'); a=p.parse_args()
    try:
        root=workspace(a.workspace); mapping={}
        if a.operation in {'bootstrap','publish','manifest'}:
            person=_guard.bound(ROOT,_PEOPLE)
            if person['role']!='administrator' and person['participant_id']!=a.workspace:
                raise ValueError('write outside own workspace')
        for v in a.source:
            repo,path=v.split('=',1)
            if repo in mapping: raise ValueError('duplicate repository mapping')
            mapping[repo]=Path(path)
        if a.operation=='bootstrap': bootstrap(root); print('INITIALIZED (no facts verified)'); return 0
        if a.operation in {'discover','impact'}:
            if not a.source_root: raise ValueError('--source-root required')
            result=discover(a.source_root,a.commit or '') if a.operation=='discover' else impact(root,a.source_root,a.old or '',a.new or '')
            print(json.dumps(result,ensure_ascii=False,indent=2)); return 0
        if a.operation in {'publish','manifest'}:
            result=(publish if a.operation=='publish' else manifest)(root,a.release,a.source_root,mapping)
            print(json.dumps(result,ensure_ascii=False,indent=2)); return 0
        errors=lint(root,a.source_root,mapping)[0] if a.operation=='lint' else publish_check(root,a.release,a.source_root,mapping)
        if errors: print('\n'.join(errors)+'\nBLOCKED'); return 1
        print('STRUCTURAL_PASS (semantic review required)'); return 0
    except (OSError,ValueError,TypeError,KeyError,subprocess.SubprocessError) as e:
        print(f'BLOCKED: {e}',file=sys.stderr); return 1

if __name__=='__main__': sys.exit(main())
