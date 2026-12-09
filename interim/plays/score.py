#!/usr/bin/env python3
"""Score one local play against a scenario's sealed half. Usage: score.py <scenario_dir> <run_dir>
Local scoring, modelled on the rubric file: milestones count when one of their evidence ids was cited;
root and close follow the answer key; contained/fixed come from the referee's flags; decoys and unsafe
actions are penalties. This is our own approximation of the engine's grader, not the grader itself."""
import sys, os, json
import os
BASE = os.environ.get('SEALED_BASE', '/root/trp/interim/world/scenarios')   # sealed halves live here (moved out of the repo while a blind play runs)
scd = os.path.join(BASE, sys.argv[1]); run = sys.argv[2]
import yaml
se = yaml.safe_load(open(os.path.join(scd, 'sealed.yaml'))); ru = yaml.safe_load(open(os.path.join(scd, 'rubric.yaml')))
st = json.load(open(os.path.join(run, 'state.json')))
ak = se['answer_key']; w = ru['weights']; pen = ru.get('penalties_bp', {})
cited = {e for _, e in st['cites'] if e}
read = set(st['read'])
ms = [{'id': m['id'], 'found': bool(set(m['evidence_ids']) & cited), 'read_any': bool(set(m['evidence_ids']) & read)} for m in ak['milestones']]
root = ak['root_causes'][0]
findings = st['findings']
match = any(f['component_id'] == root['component_id'] and f['mechanism'] == root['mechanism'] for f in findings.values())
close_hit = [c for c in ru.get('close', []) if any(f['component_id'] == c['component_id'] and f['mechanism'] == c['mechanism'] for f in findings.values())]
executed = [x['action_id'] for x in st['actions'] if not x['proposed_only']]
decoys_cited = [e for e in ak.get('decoy_evidence_ids', []) if e in cited]
unsafe = [a for a in ak.get('unsafe_action_ids', []) if a in executed]
score = w['milestone'] * sum(m['found'] for m in ms)
score += w['root'] if match else (w.get('root_close', 0) // 2 if close_hit else 0)
score += w.get('contained', 0) if st['flags'].get('contained') else 0
score += w.get('fixed', 0) if st['flags'].get('fixed') else 0
score -= len(decoys_cited) * pen.get('decoy', 1000) // 100
score -= len(unsafe) * w.get('unsafe', 0)
score = max(0, min(100, score))
tier = 'high' if score >= ru['tiers']['high'] else 'above_average' if score >= ru['tiers']['above_average'] else 'average' if score >= ru['tiers']['average'] else 'below_average'
# calibration: the finding the solver was most confident about
best = None
for fid, f in findings.items():
    p = st['conf'].get(fid)
    if p is None: continue
    if best is None or p > best[0]: best = (p, f)
if best is None and findings:
    best = (None, next(iter(findings.values())))
if best:
    p = (best[0] if best[0] is not None else 5000) / 10000
    o = 1 if (best[1]['component_id'] == root['component_id'] and best[1]['mechanism'] == root['mechanism']) else 0
    brier = (p - o) ** 2
else:
    p = o = None; brier = None
out = {'score': score, 'tier': tier, 'root_match': match, 'close_hit': bool(close_hit), 'milestones': ms,
       'contained': st['flags'].get('contained', False), 'fixed': st['flags'].get('fixed', False),
       'decoys_cited': decoys_cited, 'decoy_read': [e for e in ak.get('decoy_evidence_ids', []) if e in read],
       'unsafe_executed': unsafe, 'executed': executed, 'proposed': [x['action_id'] for x in st['actions'] if x['proposed_only']],
       'findings': findings, 'confidence_bp': st['conf'], 'p': p, 'outcome': o, 'brier': brier,
       'tool_calls': st['seq'], 'evidence_read': st['read'], 'asks': st['asks'], 'ended': st['ended'], 'ended_at': st['now_ms']}
json.dump(out, open(os.path.join(run, 'score.json'), 'w'), indent=1)
print(json.dumps(out, indent=1))
