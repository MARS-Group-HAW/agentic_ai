#!/usr/bin/env python3
"""Mechanical rubric arithmetic only. Human must verify evidence and objective conditions.

Usage: python score_rubric.py rubric_points.json
Input: {"A1":10,"A2":5,...,"D2":3} (exact 16 criterion IDs).
Does not infer objectives or grant extra penalties.
"""
import json,sys
from pathlib import Path
MAX={**{f'A{i}':10 for i in range(1,5)},**{f'B{i}':5 for i in range(1,7)},
     **{f'C{i}':5 for i in range(1,5)},**{f'D{i}':5 for i in range(1,3)}}

def main():
    if len(sys.argv)!=2:raise SystemExit('Usage: python score_rubric.py points.json')
    scores=json.loads(Path(sys.argv[1]).read_text(encoding='utf-8'))
    if set(scores)!=set(MAX):raise SystemExit(f'Missing/unexpected criterion IDs: {set(MAX)^set(scores)}')
    for key,maxi in MAX.items():
        allowed={10,5,0} if maxi==10 else {5,3,0}
        if scores[key] not in allowed or isinstance(scores[key],bool):
            raise SystemExit(f'Invalid score {key}={scores[key]}, allowed={sorted(allowed)}')
    totals={cat:sum(v for k,v in scores.items() if k.startswith(cat)) for cat in 'ABCD'}
    overall=sum(totals.values())
    print('Categories:',totals,'TOTAL:',overall,'/100')
    print('Arithmetic threshold:', 'fulfilled' if overall>=70 and totals['A']>=28 and totals['C']>=10 else 'NOT fulfilled')
    print('Official daily objective additionally requires ALL FOUR learning objectives, separately and human-evaluated.')

if __name__=='__main__':main()
