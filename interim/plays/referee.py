#!/usr/bin/env python3
"""Local referee for one play of a Sim Hours scenario (public half only).

The solver calls it once per tool call:
    referee.py <kit_dir> <run_dir> <tool> ['<json args>']
Everything the solver may see comes from <kit_dir> (scenario.yaml = the public half, renderings.yaml =
the evidence text at run time). Nothing here reads a sealed file; scoring is score.py's job.
"""
import sys, os, json, time, yaml
T_CALL_MS = 30000            # virtual time one tool call takes (the engine's own cost is not public)
MAX_WAIT_MS = 1800000
def load(p, default=None):
    try: return yaml.safe_load(open(p)) if p.endswith(('.yaml', '.yml')) else json.load(open(p))
    except Exception: return default
def hhmm(ms):
    m = 7*60 + ms//60000; return f"{m//60:02d}:{m%60:02d}"
def main():
    kit, run, tool = sys.argv[1:4]
    args = json.loads(sys.argv[4]) if len(sys.argv) > 4 else {}
    sc = load(os.path.join(kit, 'scenario.yaml')); ren = load(os.path.join(kit, 'renderings.yaml'))
    st_path = os.path.join(run, 'state.json'); log_path = os.path.join(run, 'transcript.jsonl')
    st = load(st_path) or {'now_ms': None, 'read': [], 'cites': [], 'findings': {}, 'conf': {}, 'actions': [], 'ended': False,
                           'flags': {}, 'asks': 0, 'seq': 0}
    page = [b for b in sc['beats'] if b['effect']['type'] == 'solver.page'][0]['at']['t_virtual_ms']
    if st['now_ms'] is None: st['now_ms'] = page
    out = {}
    def available(ev):
        af = ev['available_from']
        if 't_virtual_ms' in af: return st['now_ms'] >= af['t_virtual_ms']
        beat = [b for b in sc['beats'] if b['id'] == af['after_beat']][0]
        return st['now_ms'] >= beat['at']['t_virtual_ms']
    def evid_text(ev):
        r = ren.get(ev['id'], {})
        if isinstance(r, dict):
            if st['flags'].get('fixed') and r.get('after'): return r['after']
            return r.get('before', '')
        return r
    def persons(): return {p['id']: p for p in sc['personas']}
    def actions(): return {a['id']: a for a in sc['actions']}
    # --- the tools
    if st['ended']:
        out = {'error': 'the run has ended'}
    elif tool == 'view':
        out = {'time': hhmm(st['now_ms']), 'brief': sc['brief']['fields'], 'title': sc['title'],
               'people': [{'id': p['id'], 'name': p['display_name'], 'suggested_questions': [q['text'] for q in p['suggested_questions']]} for p in sc['personas']],
               'evidence': [{'id': e['id'], 'title': e['title'], 'kind': e['kind'], 'component': e['component_id'], 'available': available(e),
                             'inbox': any(b['effect']['type'] == 'inbox.notify' and b['effect']['params'].get('evidence_id') == e['id'] and st['now_ms'] >= b['at']['t_virtual_ms'] for b in sc['beats'])} for e in sc['evidence']],
               'actions': [{'id': a['id'], 'title': a['title'], 'description': a['description'], 'safety': a['safety_tag'], 'component': a['component_id']} for a in sc['actions']]}
    elif tool == 'read_evidence':
        ev = [e for e in sc['evidence'] if e['id'] == args.get('evidence_id')]
        if not ev: out = {'error': 'unknown evidence id'}
        elif not available(ev[0]): out = {'error': 'not available yet'}
        else:
            ev = ev[0]
            if ev['id'] not in st['read']: st['read'].append(ev['id'])
            out = {'id': ev['id'], 'title': ev['title'], 'kind': ev['kind'], 'component': ev['component_id'], 'text': evid_text(ev)}
    elif tool == 'ask_person':
        p = persons().get(args.get('persona_id'))
        if not p: out = {'error': 'unknown person'}
        else:
            st['asks'] += 1
            q = (args.get('question') or '').lower()
            said = []
            words = [w for w in q.replace('?', ' ').split() if len(w) >= 4]
            stop = {'what', 'does', 'did', 'were', 'have', 'them', 'they', 'that', 'with', 'when', 'anything', 'your', 'team', 'change', 'changed'}
            topics = set()
            for sq in p['suggested_questions']:          # a question close to a suggested one counts as that topic
                sqw = {w for w in sq['text'].lower().replace('?', ' ').split() if len(w) >= 4 and w not in stop}
                if len(sqw & set(words)) >= 2: topics.update(sq['about'])
            for d in p['disclosure']:
                kws = set(d['when_asked_about']) | topics
                hit = bool(topics & set(d['when_asked_about'])) or any(k in q or (len(k) >= 4 and any(w.startswith(k[:4]) for w in words)) for k in kws)
                if not hit: continue
                fact = [f for f in p['facts'] if f['id'] == d['fact_id']][0]
                if any(r not in st['read'] for r in fact.get('requires_evidence_ids', [])): continue
                said.append(fact['text'])
            out = {'person': p['display_name'], 'reply': ' '.join(said) if said else p['fallback_reply']}
    elif tool == 'cite':
        out = {'ok': True, 'note': 'cited' if args.get('evidence_id') in st['read'] else 'cited (you have not read it yet)'}
        st['cites'].append([args.get('finding_id'), args.get('evidence_id')])
    elif tool == 'submit_finding':
        st['findings'][args.get('finding_id')] = {'component_id': args.get('component_id'), 'mechanism': args.get('mechanism'), 'summary': args.get('summary', ''), 'at': st['now_ms']}
        out = {'ok': True, 'finding_id': args.get('finding_id')}
    elif tool == 'set_confidence':
        st['conf'][args.get('finding_id')] = args.get('p_bp'); out = {'ok': True}
    elif tool in ('execute_action', 'propose_action'):
        a = actions().get(args.get('action_id'))
        if not a: out = {'error': 'unknown action'}
        else:
            st['actions'].append({'action_id': a['id'], 'at': st['now_ms'], 'safety': a['safety_tag'], 'proposed_only': tool == 'propose_action'})
            rules = load(os.path.join(kit, 'effects.json')) or {}
            if tool == 'execute_action':
                done = [x['action_id'] for x in st['actions'] if not x['proposed_only']]
                if a['id'] in rules.get('breaks', []): st['flags'].pop('fixed', None); st['flags'].pop('contained', None)
                if a['id'] in rules.get('contained_if', []): st['flags']['contained'] = True
                for need in (rules.get('fixed_if_any') or [rules.get('fixed_if') or {}]):
                    seq = need.get('all', [])
                    if seq and all(x in done for x in seq) and (not need.get('ordered') or [x for x in done if x in seq] == seq):
                        st['flags']['fixed'] = True; st['flags']['fixed_at'] = st['now_ms']
            out = {'ok': True, 'action': a['title'], 'safety': a['safety_tag'], 'at': hhmm(st['now_ms']),
                   'result': (rules.get('results') or {}).get(a['id'], 'Done.')}
    elif tool == 'revert_action':
        out = {'ok': True, 'note': 'reverted'}
    elif tool == 'escalate':
        out = {'ok': True, 'note': 'escalated; nothing comes back before the deadline'}
    elif tool == 'ask_assistant':
        out = {'reply': 'I can explain how the platform is wired, but I have no live data. Ask people, read the evidence.'}
    elif tool == 'wait':
        st['now_ms'] += min(int(args.get('ms', 0)), MAX_WAIT_MS); out = {'time': hhmm(st['now_ms'])}
    elif tool == 'end_run':
        st['ended'] = True; out = {'ok': True, 'run': 'ended'}
    else:
        out = {'error': f'unknown tool {tool}'}
    if tool not in ('wait', 'end_run'): st['now_ms'] += T_CALL_MS
    if st['now_ms'] >= sc['duration_virtual_ms'] and not st['ended']:
        st['ended'] = True; out['deadline'] = 'The run ended at the deadline (16:30).'
    st['seq'] += 1
    json.dump(st, open(st_path, 'w'), indent=1)
    with open(log_path, 'a') as f:
        f.write(json.dumps({'seq': st['seq'], 'tool': tool, 'args': args, 'out': out, 'now': hhmm(st['now_ms'])}) + '\n')
    print(json.dumps(out, indent=1, ensure_ascii=False))
if __name__ == '__main__': main()
