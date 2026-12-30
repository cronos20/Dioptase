"""Print the evidence for each attempted start, including unfinished ones."""
import json, sys, statistics as stats
from dioptase import RAMP
from pathlib import Path
from datetime import datetime

def read(path):
    rows=[]
    if path.exists():
        for line in path.read_text(encoding='utf8',errors='replace').splitlines():
            try:
                rows.append(json.loads(line))
            except ValueError:
                print('INCOMPLETE LOG',path)
                break
    return rows

def report(profile):
    root=Path(__file__).resolve().parent/'runs'
    results={}
    versions=set()
    for name in ['1A','1B','1C','2B','2C','2A','3C','3A','3B','4C']:
        path=root/(profile+'-'+name)
        log=read(path/'events.jsonl')
        mem=read(path/'memory.jsonl')
        if not log:
            print(name,'MISSING')
            continue
        versions.add(tuple(log[0].get(k) for k in ['source_sha256','server_sha256','helper_sha256','python']))
        events=[x['event'] for x in log]
        ok='CLIENT_COMPLETE' in events and 'STOP' not in events and 'SERVER_EXIT' not in events[:events.index('CLIENT_COMPLETE')]
        if not any(x.get('targets') == list(RAMP) for x in log if x['event']=='CLIENT_START'):
            print(name, 'Custom or unknown ramp. Excluded from paired comparison.')
            ok=False
        print(name,'client complete' if ok else 'INCOMPLETE / STOP',log[-1].get('reason',''))
        if mem:
            times=[datetime.fromisoformat(x['utc']) for x in mem]
            gap=max([(b-a).total_seconds() for a,b in zip(times,times[1:])] or [0])
            print('  minima VRAM MiB / RAM GiB / commit GiB',
                  *(round(min(x[k] for x in mem),2) for k in ['free_mib','available_gib','commit_left_gib']),
                  'max sample gap s',round(gap,1))
        else:
            print('  NO MEMORY EVIDENCE')
        checks={x['stage'] for x in log if x['event']=='CHECKED'}
        replies={x['stage']:x for x in log if x['event']=='RESPONSE'}
        cycles=[]
        for q in log:
            if q['event']!='REQUEST' or q['target']!=492000:
                continue
            k=q['stage']
            if k not in checks:
                print('  unverified',k)
                continue
            r=replies[k]
            t=r['timings']
            row=[t['prompt_per_second'],r['first_s'],t['predicted_per_second']]
            p=r['usage']['prompt_tokens']
            print(' ',k,'total / new / delta',p,t['prompt_n'],p-q['text_estimate'],
                  'prefill / first s / decode',*(round(v,2) for v in row))
            if ok and name!='4C':
                results[name]=(row,q['text_sha256'],p)
            if k.startswith('soak-'):
                samples=[x for x in mem if x['stage']==k]
                if samples:
                    cycles.append([min(x[f] for x in samples) for f in ['free_mib','available_gib']])
        if len(cycles)>=10:
            print('  soak cycles',len(cycles),'change in median minima last 3 minus first 3, MiB / GiB',
                  *(round(stats.median(c[i] for c in cycles[-3:])-stats.median(c[i] for c in cycles[:3]),2) for i in range(2)))
    if len(versions)!=1 or not all(next(iter(versions))):
        print('INVALID comparison: inconsistent or missing config, interpreter or code hashes')
        return
    if len(results)!=9:
        print('Screen incomplete. All attempts remain in the record.')
        return
    for b in '123':
        a,c,d=[results[b+arm] for arm in 'ABC']
        if len({a[1],c[1],d[1]})!=1 or a[2]!=c[2] or not 32<=d[2]-c[2]<=1100:
            print('INVALID paired input or image delta',b)
            return
        print('Block',b,'C minus B prompt tokens incl. image wrappers',d[2]-c[2])
    for base,test in [('A','B'),('B','C')]:
        ratios=[stats.median(results[b+test][0][i]/results[b+base][0][i] for b in '123') for i in range(3)]
        print(test+'/'+base,'median paired prefill / TTFT / decode ratios',*(round(x,3) for x in ratios),
              'REVIEW SPEED' if ratios[0]<.90 or ratios[1]>1.15 or ratios[2]<.85 else 'within speed bands')
    print('Review all starts, event logs, telemetry and soak separately. This report does not certify stability.')

if __name__=='__main__':
    report(sys.argv[1])
