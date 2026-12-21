#!/usr/bin/env python3
"""Deterministic helpers. No network or writes to the researched source."""
import argparse
import hashlib
from urllib.parse import unquote, urlsplit
import tempfile
import os
import shutil
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
def participants():
    return json.loads((ROOT/'access-control/participants.json').read_text())['participants']

def profile_for(name):
    p=next((p for p in participants() if p['participant_id']==name),None)
    if not p: raise ValueError('unknown workspace: '+str(name))
    if p['participant_id']=='serge' and p.get('profiles',{}).get('llm-wiki')=='professional':
        path=ROOT/p['workspace']/'LLM-wiki/profile.json'
        if path.is_file(): return json.loads(path.read_text())
    return json.loads((ROOT/'LLM-wiki/profiles/educational.json').read_text())

def default_workspace():
    cwd=Path.cwd().resolve()
    if cwd.is_relative_to(ROOT):
        parts=cwd.relative_to(ROOT).parts
        if parts:
            for p in participants():
                if parts[0]==p['workspace'].rstrip('/'): return p['participant_id']
    return None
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
    entry=next((p for p in participants() if p['participant_id']==name),None)
    if not entry: raise ValueError('Specify --workspace or run from your personal folder')
    user = inside(ROOT, entry['workspace'])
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
    if not ref or ref.startswith('-') or any(c in ref for c in '\n\r\0'):
        raise ValueError('invalid Git revision')
    result = git(root, 'rev-parse', '--verify', '--end-of-options', ref + '^{commit}').decode().strip()
    if not SHA.fullmatch(result):
        raise ValueError('revision did not resolve to a commit')
    return result


def source_text(root, commit, path):
    commit_sha(root, commit)
    spec = commit+':'+path
    if git(root, 'cat-file', '-t', spec).strip() != b'blob':
        raise ValueError('not a Git blob')
    return git(root, 'show', spec).decode('utf-8')


def discover(root, commit):
    commit = commit_sha(root, commit)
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
    atomic_text(p,json.dumps(obj,ensure_ascii=False,indent=2)+'\n')

def atomic_text(p,text):
    with tempfile.NamedTemporaryFile(mode='w',encoding='utf-8',dir=p.parent,delete=False) as f:
        tmp=Path(f.name); f.write(text)
    try: os.replace(tmp,p)
    finally:
        if tmp.exists(): tmp.unlink()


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


def register_source(root, checkout, repo, path, revision='HEAD'):
    if not repo or not repo.strip() or not path or path.startswith('/') or '..' in Path(path).parts or '\n' in path or '\0' in path:
        raise ValueError('invalid repository or source path')
    commit = commit_sha(checkout, revision)
    source_text(checkout, commit, path)
    records = registry(root)
    for entry in records.values():
        if (entry['repo'], entry['commit'], entry['path']) == (repo, commit, path):
            return entry
    number = 1
    while f'S-{number}' in records:
        number += 1
    entry = {'id': f'S-{number}', 'repo': repo, 'commit': commit, 'path': path}
    records[entry['id']] = entry
    write_json(inside(root, 'wiki/sources.json'), {'sources': list(records.values())})
    return entry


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


def check_links(root, paths):
    errors = []
    for path in paths:
        lines = list(markdown_lines(path.read_text(encoding='utf-8')))
        definitions = {}
        definition_pattern = re.compile(r'^ {0,3}\[([^]]+)\]:\s*(?:<([^>]+)>|(\S+))')
        inline_pattern = re.compile(r'!?\[[^]\n]*\]\(\s*(?:<([^>]+)>|([^\s)]+))(?:\s+["\'][^"\']*["\'])?\s*\)')
        reference_pattern = re.compile(r'!?\[([^]\n]+)\]\[([^]\n]*)\]')
        for line in lines:
            match = definition_pattern.match(line)
            if match:
                definitions[' '.join(match.group(1).lower().split())] = match.group(2) or match.group(3)
        for line in lines:
            if definition_pattern.match(line):
                continue
            inline_matches = list(inline_pattern.finditer(line))
            reference_matches = list(reference_pattern.finditer(line))
            links = [match.group(1) or match.group(2) for match in inline_matches]
            for match in reference_matches:
                label = ' '.join((match.group(2) or match.group(1)).lower().split())
                if label not in definitions:
                    errors.append(f'{path.relative_to(root)}: undefined reference {label}')
                else:
                    links.append(definitions[label])
            masked = list(line)
            for match in inline_matches + reference_matches:
                masked[match.start():match.end()] = ' ' * (match.end() - match.start())
            for match in re.finditer(r'!?\[([^]\n]+)\]', ''.join(masked)):
                label = ' '.join(match.group(1).lower().split())
                if label in definitions:
                    links.append(definitions[label])
            for link in links:
                parsed = urlsplit(link)
                if parsed.scheme or parsed.netloc:
                    continue
                target = (path.parent / unquote(parsed.path)).resolve() if parsed.path else path.resolve()
                if not target.is_relative_to(root.resolve()) or not target.is_file():
                    errors.append(f'{path.relative_to(root)}: broken/escaping link {link}')
                    continue
                if parsed.fragment and target.suffix.lower() == '.md':
                    anchors = set()
                    counts = {}
                    for source_line in markdown_lines(target.read_text(encoding='utf-8')):
                        anchors.update(re.findall(r'<(?:a|span)\b[^>]*(?:id|name)=["\']([^"\']+)', source_line, re.I))
                        heading = re.match(r'^ {0,3}#{1,6}\s+(.+?)\s*#*\s*$', source_line)
                        if heading:
                            name = re.sub(r'[^\w\- ]', '', heading.group(1).lower()).replace(' ', '-')
                            count = counts.get(name, 0)
                            counts[name] = count + 1
                            anchors.add(name if count == 0 else f'{name}-{count}')
                    if unquote(parsed.fragment) not in anchors:
                        errors.append(f'{path.relative_to(root)}: broken anchor {link}')
    return errors


def lint(root,source_root=None,source_map=None,profile=None):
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
            if len(rel.parts)!=2 or rel.parts[0] not in (set(profile['article_types']) if profile else TYPES):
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
        errors.extend(check_links(root, sorted(folder.rglob('*.md'))))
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
    errors = check_links(root, sorted(dest.rglob('*.md')))
    if errors: raise ValueError('\n'.join(errors))
    for p in sorted(dest.rglob('*')):
        inside(dest,p.relative_to(dest))
        if p.is_dir() or p.name=='manifest.json': continue
        if p.suffix not in {'.md','.mmd','.puml'}: raise ValueError(f'unsupported output: {p.name}; retain Markdown or diagram sources in release')
        rel=p.relative_to(dest).as_posix()
        # coverage lists non-verified claims, explicitly not published as facts.
        ids=[] if rel=='coverage.md' else sorted(set(CID.findall(p.read_text(encoding='utf-8'))))
        if p.suffix=='.mmd':
            diagram=p.read_text(encoding='utf-8')
            if not re.search(r'(?m)^\s*(?:flowchart|graph)\s+(?:TB|TD|BT|RL|LR)\b', diagram):
                raise ValueError(f'{rel}: missing Mermaid flowchart declaration')
        if p.suffix=='.puml':
            diagram=p.read_text(encoding='utf-8')
            if '@startuml' not in diagram or '@enduml' not in diagram: raise ValueError(f'{rel}: missing PlantUML delimiters')
        if not ids and rel not in {'coverage.md','README.md'} and 'STATUS: MISSING_EVIDENCE' not in p.read_text(encoding='utf-8'): raise ValueError(f'no claim IDs: {rel}')
        for cid in ids:
            if facts.get(cid,{}).get('status')!='VERIFIED': raise ValueError(f'{rel}: {cid} not VERIFIED')
        total+=len(ids); entries.append({'path':rel,'sha256':sha_file(p),'claims':ids})
    if not total: raise ValueError('no VERIFIED claims in release')
    if not any(e['path']=='coverage.md' for e in entries): raise ValueError('missing coverage.md')
    return entries


def manifest_data(root,release,facts,profile=None):
    entries=doc_entries(root,release,facts)
    required=list(profile['required_outputs']) if profile else []
    present={e['path'] for e in entries if (e['claims'] or e['path']=='coverage.md') and 'STATUS: MISSING_EVIDENCE' not in (release_dir(root,release)/e['path']).read_text(encoding='utf-8')}
    coverage = release_dir(root,release)/'coverage.md'
    if coverage.exists() and not any(line.strip() and not line.lstrip().startswith('#') for line in markdown_lines(coverage.read_text(encoding='utf-8'))):
        present.discard('coverage.md')
    missing=[n for n in required if n+'.md' not in present and n+'.mmd' not in present and n+'.puml' not in present]
    missing_artifacts=[name for name in (profile.get('required_artifacts',[]) if profile else []) if name not in present]
    if profile and 'component-diagram.mmd' in profile.get('required_artifacts', []):
        diagram = release_dir(root,release)/'component-diagram.mmd'
        architecture = release_dir(root,release)/'architecture.md'
        if diagram.is_file() and architecture.is_file():
            blocks = re.findall(r'(?ms)^ {0,3}```mermaid\s*\n(.*?)^ {0,3}```\s*$', architecture.read_text(encoding='utf-8'))
            if not any(block.strip() == diagram.read_text(encoding='utf-8').strip() for block in blocks):
                missing_artifacts.append('architecture.md:embedded-mermaid')
        elif 'component-diagram.mmd' not in missing_artifacts:
            missing_artifacts.append('architecture.md:embedded-mermaid')
    return {'release':release,'status':'DRAFT_INCOMPLETE' if missing or missing_artifacts else 'DRAFT_READY_FOR_REVIEW','snapshot':snapshot(root),'files':entries,'missing_outputs':missing,'missing_artifacts':missing_artifacts}

def manifest(root,release,source_root=None,source_map=None,profile=None):
    errors,facts=lint(root,source_root,source_map,profile)
    if errors: raise ValueError('\n'.join(errors))
    dest=release_dir(root,release)
    if not dest.is_dir(): raise ValueError('missing release directory')
    m=manifest_data(root,release,facts,profile)
    write_json(inside(dest,'manifest.json'),m)
    return m


def publish(root,release,source_root=None,source_map=None,profile=None):
    errors,facts=lint(root,source_root,source_map,profile)
    if errors: raise ValueError('\n'.join(errors))
    if not any(f['status']=='VERIFIED' for f in facts.values()): raise ValueError('no VERIFIED claims; research required')
    dest=release_dir(root,release); dest.mkdir(parents=True,exist_ok=False)
    try:
        groups={}; gaps=[]
        for cid,f in sorted(facts.items()):
            if f['status']!='VERIFIED': gaps.append(f'- {cid} ({f["status"]}): {f["text"]}'); continue
            typ=f['article'].split('/')[0]; groups.setdefault(CATEGORIES[typ],[]).append(f'- {f["text"]} [{cid}; {f["citations"]}] — [Wiki](../../wiki/{f["article"]})')
        for name,rows in groups.items():
            (dest/(name+'.md')).write_text('# '+name+'\n\n'+'\n'.join(rows)+'\n',encoding='utf-8')
        missing=sorted((set(profile['required_outputs']) if profile else set(CATEGORIES.values()))-groups.keys()-{'coverage'})
        if profile:
            for name in missing:
                atomic_text(dest/(name+'.md'),'# '+name+'\n\nSTATUS: MISSING_EVIDENCE\n\nНедостаточно проверенных сведений. Требуется исследование.\n')
        (dest/'coverage.md').write_text('# Пробелы и полнота\n\n'+('\n'.join(gaps) or 'Нет зарегистрированных непроверенных фактов.')+'\n\nКатегории без опубликованных фактов: '+', '.join(missing)+'\n\nПолнота не доказана. Требуется независимое ревью.\n',encoding='utf-8')
        return manifest(root,release,source_root,source_map,profile)
    except Exception:
        shutil.rmtree(dest)
        raise


def publish_check(root,release,source_root=None,source_map=None,profile=None):
    errors,facts=lint(root,source_root,source_map,profile)
    if errors: return errors
    try:
        dest=release_dir(root,release); m=read_json(inside(dest,'manifest.json'))
        if m!=manifest_data(root,release,facts,profile): errors.append('manifest does not match current Wiki/draft or required outputs')
    except (OSError,ValueError,KeyError,TypeError) as e: errors.append(str(e))
    return errors


def impact(root,checkout,old,new):
    old = commit_sha(checkout, old); new = commit_sha(checkout, new)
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
    covered={e['path'] for sid,e in src.items() if sid in affected}
    direct_articles=[]
    for p in articles(root):
        if any(m and m.group(1) in claims for m in (FACT.fullmatch(line) for line in markdown_lines(p.read_text()))):
            direct_articles.append(p.relative_to(root).as_posix())
    related=[]
    direct_paths={root/p for p in direct_articles}
    for p in articles(root):
        if p in direct_paths: continue
        for link in LINK.findall(p.read_text()):
            if (p.parent/link.split('#')[0]).resolve() in direct_paths:
                related.append(p.relative_to(root).as_posix()); break
    return {'old':old,'new':new,'changed_paths':sorted(changed),'uncovered_paths':sorted(changed-covered),'affected_sources':sorted(affected),'affected_claims':sorted(claims),'affected_articles':sorted(direct_articles),'related_review_candidates':sorted(related),'affected_documents':sorted(outputs),'note':'Direct matches and immediate backlinks; inspect transitive relations and uncovered paths. No files changed.'}

def mark_stale(root,checkout,old,new):
    result=impact(root,checkout,old,new); ids=set(result['affected_claims'])
    for p in articles(root):
        text=p.read_text(encoding='utf-8'); lines=[]
        for line in text.splitlines(keepends=True):
            m=FACT.fullmatch(line.rstrip('\r\n'))
            if m and m.group(1) in ids and m.group(2) in {'VERIFIED','INFERRED'}:
                line=re.sub(r'^(\- C-[A-Za-z0-9_-]+\s*\|\s*)[A-Z]+',r'\g<1>STALE',line,count=1)
            lines.append(line)
        new_text=''.join(lines)
        if new_text!=text: atomic_text(p,new_text)
    result['note']='Direct verified/inferred claims marked STALE. Recheck candidates and uncovered paths; update source records, index and log.'
    return result

def review_check(root,release,source_root=None,source_map=None,profile=None):
    errors=publish_check(root,release,source_root,source_map,profile)
    if errors:return errors
    m=read_json(release_dir(root,release)/'manifest.json')
    if m['status']!='DRAFT_READY_FOR_REVIEW':return ['missing required outputs/artifacts: '+', '.join(m['missing_outputs']+m['missing_artifacts'])]
    try:
        report=read_json(inside(root,'reports/review-'+release+'.json'))
        if report.get('snapshot')!=m['snapshot'] or report.get('files')!=m['files']:errors.append('review does not match current draft')
        if not report.get('author') or not report.get('reviewer') or report['author']==report['reviewer']:errors.append('review requires separate author and reviewer labels')
        if report.get('verdict')!='PASS':errors.append('semantic review not PASS')
        needed={cid for f in m['files'] for cid in f['claims']}
        if not needed<=set(report.get('checked_claims',[])):errors.append('review does not cover all published claims')
        if not isinstance(report.get('notes'),str) or not report['notes'].strip():errors.append('review notes required')
    except (OSError,ValueError,KeyError,TypeError) as e: errors.append(str(e))
    return errors


def main():
    p=argparse.ArgumentParser();p.add_argument('operation',choices=['bootstrap','discover','register-source','lint','publish','manifest','publish-check','impact','mark-stale','review-check']);p.add_argument('--workspace');p.add_argument('--source-root',type=Path);p.add_argument('--source',action='append',default=[],metavar='REPO=PATH');p.add_argument('--commit');p.add_argument('--repo');p.add_argument('--path');p.add_argument('--old');p.add_argument('--new');p.add_argument('--release');a=p.parse_args()
    try:
        name=a.workspace or default_workspace();root=workspace(name);profile=profile_for(name);mapping={}
        for v in a.source:
            repo,path=v.split('=',1)
            if repo in mapping:raise ValueError('duplicate repository mapping')
            mapping[repo]=Path(path)
        if a.operation=='bootstrap':bootstrap(root);print('INITIALIZED (no facts verified)');return 0
        if a.operation == 'register-source':
            if not a.source_root or not a.repo or not a.path: raise ValueError('--source-root, --repo and --path required')
            result = register_source(root, a.source_root, a.repo, a.path, a.commit or 'HEAD')
            print(json.dumps(result, ensure_ascii=False, indent=2)); return 0
        if a.operation in {'discover','impact','mark-stale'}:
            if not a.source_root:raise ValueError('--source-root required')
            if a.operation=='discover':result=discover(a.source_root,a.commit or git(a.source_root,'rev-parse','HEAD').decode().strip())
            else:result=(mark_stale if a.operation=='mark-stale' else impact)(root,a.source_root,a.old or '',a.new or git(a.source_root,'rev-parse','HEAD').decode().strip())
            print(json.dumps(result,ensure_ascii=False,indent=2));return 0
        if a.operation in {'publish','manifest'}:
            result=(publish if a.operation=='publish' else manifest)(root,a.release,a.source_root,mapping,profile);print(json.dumps(result,ensure_ascii=False,indent=2));return 0
        if a.operation=='lint':errors=lint(root,a.source_root,mapping,profile)[0]
        elif a.operation=='publish-check':errors=publish_check(root,a.release,a.source_root,mapping,profile)
        else:errors=review_check(root,a.release,a.source_root,mapping,profile)
        if errors:print('\n'.join(errors)+'\nBLOCKED');return 1
        if a.operation == 'publish-check':
            status = read_json(release_dir(root, a.release)/'manifest.json')['status']
            print(f'STRUCTURAL_PASS; {status} (semantic review required)')
        else:
            print('REVIEW_RECORD_PASS (human approval remains separate)' if a.operation=='review-check' else 'STRUCTURAL_PASS (semantic review required)')
        return 0
    except (OSError,ValueError,TypeError,KeyError,subprocess.SubprocessError) as e:
        print(f'BLOCKED: {e}',file=sys.stderr);return 1
if __name__=='__main__':sys.exit(main())
