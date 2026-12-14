#!/usr/bin/env python3
"""Cross-check explicit CI run IDs in course ledger against a GitHub CSV export.

USAGE CSV must have `actor_type` or `category`, `run_id` and `credits`.
GITHUB CSV must have `run_id` (one distinct GitHub Actions execution per row).
Unknown fields or missing IDs are flagged, not assumed zero. No network calls.

Usage: python reconcile_ci_credits.py costs/usage.csv github_ci_runs.csv
"""
import argparse,csv
from pathlib import Path

def rows(p):
    with p.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))

def main():
    a=argparse.ArgumentParser(description=__doc__);a.add_argument('usage_csv',type=Path);a.add_argument('github_csv',type=Path)
    args=a.parse_args();ledger=rows(args.usage_csv);remote=rows(args.github_csv)
    if not remote or not set(('run_id',)).issubset(remote[0]):raise SystemExit('GitHub CSV requires run_id column')
    gh={str(r['run_id']).strip() for r in remote if str(r.get('run_id','')).strip()}
    ci=[x for x in ledger if str(x.get('actor_type','')).lower()=='ci' or str(x.get('category','')).lower()=='ci']
    billed={str(x.get('run_id','')).strip() for x in ci if str(x.get('run_id','')).strip()}
    missing=sorted(gh-billed);extras=sorted(billed-gh)
    invalid=[]
    for r in ci:
        run=str(r.get('run_id','')).strip();price=r.get('credits','').strip()
        if not run or price not in ('1','1.0','1.00'):invalid.append({'run_id':run or '<blank>','credits':price or '<blank>'})
    print(f'GitHub runs: {len(gh)}; booked unique explicit run IDs: {len(billed)}')
    print('Missing IDs:', missing)
    print('Ledger IDs not in export:',extras)
    print('Rows with absent ID or non-1 run credit:',invalid)
    print('Minimum missing CI credits:',len(missing))
    if missing or invalid:raise SystemExit(1)

if __name__=='__main__':main()
