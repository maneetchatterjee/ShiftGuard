"""Preserve every diagnostic outcome and extract logged failure mechanisms."""
from pathlib import Path
import gzip,json,csv
from collections import Counter

ROOT=Path(__file__).resolve().parents[1]

def main():
    run=ROOT/'results/diagnostic'
    if not (run/'completion.json').exists():raise RuntimeError('complete diagnostic first')
    rows=[];summary={}
    for path in sorted((run/'test').glob('*.json.gz')):
        with gzip.open(path,'rt') as f:ep=json.load(f)
        trace=ep['trace'];events=Counter(k for t in trace for k in t['events'])
        first=next((t['t'] for t in trace if t['events']),None)
        row={k:ep[k] for k in ('episode_id','method','condition','seed','success','unsafe_episode','steps')}
        row.update(startup_failure=ep.get('startup_failure',''),first_violation_step=first,
                   abort_reason=next((t['reason'] for t in trace if t['decision']=='ABORT'),''),
                   hold_steps=sum(t['decision']=='SAFE_STOP' for t in trace),
                   peak_hazard_force=max((t['peak_hazard_force'] for t in trace),default=None),
                   events=json.dumps(dict(events),sort_keys=True),
                   decisions=json.dumps(dict(Counter(t['decision'] for t in trace)),sort_keys=True),
                   trace=str(path.relative_to(ROOT)).replace('\\','/'))
        rows.append(row)
        group=summary.setdefault(ep['method'],{'episodes':0,'failed_tasks':0,'unsafe_episodes':0,'startup_failures':0,'prolonged_hold_aborts':0,'event_steps':Counter()})
        group['episodes']+=1;group['failed_tasks']+=int(not ep['success']);group['unsafe_episodes']+=ep['unsafe_episode']
        group['startup_failures']+=int(bool(row['startup_failure']))
        group['prolonged_hold_aborts']+=int(row['abort_reason']=='prolonged_hold')
        group['event_steps'].update(events)
    with (run/'failure_analysis.csv').open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
    (run/'failure_analysis.json').write_text(json.dumps(summary,indent=2)+'\n')
    lines=['# Logged diagnostic failures','',
        'All held-out episodes are retained. Event counts refer to affected control steps, not independent contacts or failures. Force values are simulator measurements. Task failure alone does not identify its cause.','',
        '|Method|Episodes|Task failures|Unsafe episodes|Startup failures|Prolonged-hold aborts|',
        '|---|---:|---:|---:|---:|---:|']
    for method,s in sorted(summary.items()):
        lines.append('|'+method+'|'+'|'.join(str(s[k]) for k in ('episodes','failed_tasks','unsafe_episodes','startup_failures','prolonged_hold_aborts'))+'|')
    lines+=['','Per-episode traces, first violation time, abort reason, force and event types are in results/diagnostic/failure_analysis.csv. Reasons are logged controller states; causal attribution requires further matched controls.','']
    (ROOT/'docs/failure_analysis.md').write_text('\n'.join(lines))
    print(json.dumps(summary,indent=2))

if __name__=='__main__':main()
