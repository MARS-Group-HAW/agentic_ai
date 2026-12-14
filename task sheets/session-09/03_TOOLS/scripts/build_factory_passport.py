#!/usr/bin/env python3
"""Compile an evidence-linked Factory Passport without guessing missing metrics.

Usage:
 python 03_TOOLS/scripts/build_factory_passport.py \
   01_STUDENTS/templates/factory_passport.example.json --output factory_passport.md

Input is explicit team-reviewed data. This does NOT scrape private GitHub, verify URLs,
collect credit values or infer a quality score automatically.
"""
from __future__ import annotations
import argparse,json
from pathlib import Path

def value(v):
    if v is None or v=='' or v=='unknown':return '**unknown / nicht belegt**'
    if isinstance(v,bool):return 'yes' if v else 'no'
    return str(v)

def escape_pipe(v):return value(v).replace('|','\\|').replace('\n',' ')

def render(record):
    e=record.get('evidence') or {}
    prod=record.get('products') or []
    lines=['# Software Factory Passport', '',
      f"**Software company:** {value(record.get('team'))}",
      f"**Factory repository:** {value(record.get('factory_repository'))}",
      f"**Start commit:** `{value(record.get('factory_start_commit'))}`  ",
      f"**Final commit:** `{value(record.get('factory_final_commit'))}`",'',
      '## Three customer products', '', '| Customer | Product repo | Release commit | Customer accepted? |',
      '|---|---|---|---|']
    for p in prod:lines.append('| '+' | '.join(escape_pipe(p.get(k)) for k in ('customer','repository','release_commit','accepted'))+' |')
    lines+=['','## Measurable work (only supplied evidence)','',
      '| Metric | Value |','|---|---|']
    keys=[('real_agent_runs','Real agent/tool runs'),('independent_tests_passed','Independent tests passed'),
          ('faults_blocked','Faults demonstrably blocked'),('human_approvals_recorded','Recorded human approvals'),
          ('ci_runs_total','GitHub CI runs (all successes and failures)'),('known_credits_total','Known total credits'),
          ('unknown_cost_items','Unpriced/unverified cost items'),('factory_interventions_tested','Factory interventions actually compared')]
    for k,label in keys:lines.append(f'| {label} | {escape_pipe(e.get(k))} |')
    lines+=['','## Evidence of development from beginning to end','',
        '| At the beginning | Now | Proof (commit/run/test) |','|---|---|---|']
    for x in record.get('capability_growth') or []:
        lines.append('| '+' | '.join(escape_pipe(x.get(k)) for k in ('at_start','at_end','proof'))+' |')
    ch=record.get('challenge') or {}
    lines+=['','## Final Factory Challenge','',
      f"- Brief: {value(ch.get('brief_id'))}",
      f"- Candidate: `{value(ch.get('candidate_commit'))}`",
      f"- Independent acceptance: **{value(ch.get('passed'))}/{value(ch.get('total'))}**",
      f"- Human GO/NO-GO: **{value(ch.get('human_decision'))}**",
      f"- Rollback commit, if applicable: `{value(ch.get('rollback_commit'))}`",'',
      '## Factory Readiness Statement', '',value(record.get('readiness_statement')), '',
      '**Most important remaining risk:** '+value(record.get('material_remaining_risk')),'',
      'Evidence index: '+value(record.get('evidence_index')),'',
      '> This is an evidence summary, not an automatically certified maturity rating. Unknown is never counted as zero.']
    return '\n'.join(lines)+'\n'

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('input_json',type=Path)
    p.add_argument('--output',type=Path,default=Path('factory_passport.md'))
    a=p.parse_args()
    r=json.loads(a.input_json.read_text(encoding='utf-8'))
    if not isinstance(r.get('products'),list) or not isinstance(r.get('evidence'),dict):
        raise SystemExit('Expected products list and evidence object')
    for metric in ('real_agent_runs','independent_tests_passed','faults_blocked','human_approvals_recorded','ci_runs_total','known_credits_total'):
        v=r['evidence'].get(metric)
        if v is not None and (isinstance(v,bool) or not isinstance(v,(int,float)) or v<0):
            raise SystemExit(f'Invalid value for {metric}: use a non-negative number or null (unknown)')
    a.output.parent.mkdir(parents=True,exist_ok=True)
    a.output.write_text(render(r),encoding='utf-8')
    print('Wrote',a.output)

if __name__=='__main__':main()
