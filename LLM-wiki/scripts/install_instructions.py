#!/usr/bin/env python3
"""Append project instructions, retaining existing policy byte-for-byte."""
import argparse
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]

def install(target, fragment):
    if (not target.resolve().is_relative_to(ROOT) or not fragment.resolve().is_relative_to(ROOT)
            or any(p.is_symlink() for item in (target, fragment) for p in (item, *item.parents) if p == ROOT or ROOT in p.parents)):
        raise ValueError('unsafe path')
    block=fragment.read_bytes().strip()
    marker=block.splitlines()[0]
    old=target.read_bytes() if target.exists() else b''
    if marker in old:
        if block not in old:
            raise ValueError(f'{target}: existing block differs; review manually')
        print(f'unchanged {target.relative_to(ROOT)}')
        return
    with target.open('ab') as f:
        f.write((b'\n\n' if old else b'')+block+b'\n')
    print(f'updated {target.relative_to(ROOT)}')

if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('profile', choices=['root','serge','both']); a=p.parse_args()
    if a.profile in ['root','both']:
        install(ROOT/'AGENTS.md', ROOT/'LLM-wiki/install/root-agents.md')
    if a.profile in ['serge','both']:
        install(ROOT/'serge/AGENTS.md', ROOT/'serge/LLM-wiki/install/agents.md')
