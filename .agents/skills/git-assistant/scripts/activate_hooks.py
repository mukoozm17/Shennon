#!/usr/bin/env python3
"""Explicit opt-in for the tracked hooks; never replace an existing custom hook chain."""
import sys
from pathlib import Path
from git_guard import root_at, run, val, Blocked, load_policy, bound

def main():
    try:
        root=root_at(Path.cwd());people,_,_=load_policy(root);bound(root,people)
        existing=run(root,'config','--get-all','core.hooksPath',check=False).stdout.decode().splitlines()
        if existing==['.githooks']: print('UNCHANGED .githooks'); return 0
        if existing: raise Blocked('existing core.hooksPath; inspect manually, do not overwrite')
        if len(val(root,'worktree','list','--porcelain').split('worktree '))>2: raise Blocked('multiple worktrees: local config is shared; administrator review')
        path=Path(val(root,'rev-parse','--git-path','hooks'));path=path if path.is_absolute() else root/path
        if path.exists() and any(p.is_file() and not p.name.endswith('.sample') for p in path.iterdir()): raise Blocked('existing active hook files; administrator review')
        for name in ('pre-commit','pre-merge-commit','pre-push'):
            p=root/'.githooks'/name
            if p.is_symlink() or not p.is_file() or not p.stat().st_mode & 0o111: raise Blocked('missing/non-executable hook: '+name)
        run(root,'config','--local','core.hooksPath','.githooks');print('PASS .githooks activated');return 0
    except (OSError,ValueError) as e: print('BLOCKED:',e,file=sys.stderr);return 1
if __name__=='__main__': sys.exit(main())
