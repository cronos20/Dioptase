"""Local-only Windows benchmark helper for the December 21 Dioptase server."""
import argparse, base64, ctypes, hashlib, itertools, json, os, random, re
import socket, struct, subprocess, sys, time, zlib
from concurrent.futures import Future
from datetime import datetime, timezone
from pathlib import Path
from threading import Thread
from urllib.request import build_opener, ProxyHandler, Request
from urllib.error import HTTPError

ROOT = Path(__file__).resolve().parent
BASE = 'http://127.0.0.1:18080'
LIMIT = 2048
CTX = 524288
RAMP = (8192, 32751, 245000, 492000)


def targets(value):
    try:
        values = tuple(map(int, value.split(',')))
    except ValueError as exc:
        raise argparse.ArgumentTypeError('Use comma-separated token counts') from exc
    if not (1 <= len(values) <= 12 and values == tuple(sorted(set(values)))
            and values[0] >= 1024 and values[-1]+64+1100+LIMIT+8192 <= CTX):
        raise argparse.ArgumentTypeError('Use 1–12 increasing targets in 1024..512884')
    return values


def require(ok, message):
    if not ok:
        raise RuntimeError(message)

def now():
    return datetime.now(timezone.utc).isoformat()

def digest(data):
    return hashlib.sha256(data).hexdigest()

def write(path, d):
    with path.open('a', encoding='utf-8') as f:
        f.write(json.dumps(dict(utc=now(), **d), ensure_ascii=True) + '\n')
        f.flush()
        os.fsync(f.fileno())

def record(event, **data):
    write(out/'events.jsonl', dict(event=event, **data))
    print(now(), event, data.get('stage',''), data.get('reason',''), flush=True)

def config(src, arm):
    c = json.loads(src.read_text(encoding='utf-8-sig'))
    a, e, v = c['args'], c['env'], c['vision']
    for name, val in {'--max-context':'524288','--kv':'int8','--kv-resident':'32768',
                      '--vram-reserve-mib':'1024','--prefill':'auto:16384','--draft':'dflash2',
                      '--spec':'6','--draft-cap':'6','--draft-conf':'0.2','--spec-min-p':'0',
                      '--draft-tap':'block-input','--draft-fallback':'none','--lookup-chain':'3'}.items():
        require(a.count(name)==1 and str(a[a.index(name)+1])==val, 'Check daily flag '+name)
    for k, val in {'STRATA_EXPERT_SLOTS_MAX':'8700','STRATA_XTX_FUSE':'169225346',
                   'STRATA_PREFILL_CPU_SHARE':'0'}.items():
        require(str(e.get(k))==val, 'Check daily setting '+k)
    require(v.get('gpu') is False and not v.get('elastic') and int(v['threads'])==16 and int(v['max_tokens'])==1024
            and all(v.get(k) for k in ['exe','mmproj','model']), 'Check CPU vision block')
    require(c.get('backend')=='hip' and '--mtp' not in a and not c.get('lazy_load'), 'Need daily HIP setup')
    if arm=='A':
        del c['vision']
    c.update(host='127.0.0.1', port=18080, open_browser=False, log=str(out/'engine.log'))
    return c

def launch(args):
    terminal = args.terminal.resolve()
    require((terminal/'serve'/'server.py').is_file(), 'Check --terminal')
    src = args.config.resolve()
    cfg = config(src, args.arm)
    with socket.socket() as s:
        s.bind(('127.0.0.1',18080))
    out.mkdir(parents=True, exist_ok=False)
    path = out/'config.json'
    path.write_text(json.dumps(cfg, indent=2), encoding='utf-8')
    record('START', arm=args.arm, block=args.block, profile=args.profile,
           source_sha256=digest(src.read_bytes()),config_sha256=digest(path.read_bytes()),
           server_sha256=digest((terminal/'serve'/'server.py').read_bytes()),
           helper_sha256=digest(Path(__file__).read_bytes()), python=sys.version)
    cmd = [sys.executable,'serve/server.py','--engine','strata','--config',str(path),
           '--host','127.0.0.1','--port','18080']
    print(subprocess.list2cmdline(cmd), flush=True)
    print("Server output is in console.log. Use Ctrl+C here to stop the server.",flush=True)
    with (out/'console.log').open('wb') as f:
        code = subprocess.call(cmd, cwd=terminal, stdout=f, stderr=subprocess.STDOUT)
    record('SERVER_EXIT', code=code)
    return code

def call(path, data=None, stream=False):
    headers={'Content-Type':'application/json','Accept':'text/event-stream' if stream else 'application/json'}
    if os.getenv('DIOPTASE_KEY'):
        headers['Authorization']='Bearer '+os.environ['DIOPTASE_KEY']
    body=None if data is None else json.dumps(data).encode()
    try:
        r=build_opener(ProxyHandler({})).open(Request(BASE+path,body,headers),timeout=240 if data else 5)
    except HTTPError as e:
        raise RuntimeError(f'HTTP {e.code}: {e.read(600)!r}') from e
    if stream:
        return r
    with r:
        return json.load(r)

def memory():
    # System-wide commit and physical availability from Windows PSAPI, both in pages.
    class Info(ctypes.Structure):
        _fields_=[('cb',ctypes.c_uint32)]+[(n,ctypes.c_size_t) for n in
                  'commit limit peak phys avail cache kt kp kn size'.split()]+[
                  (n,ctypes.c_uint32) for n in ['handles','processes','threads']]
    p=Info()
    p.cb=ctypes.sizeof(p)
    require(ctypes.windll.psapi.GetPerformanceInfo(ctypes.byref(p),p.cb),'GetPerformanceInfo failed')
    return p.avail*p.size/2**30, (p.limit-p.commit)*p.size/2**30

def sample(stage, initial=False):
    status=call('/v1/status')
    g=status['machine']['gpu'] or {}
    require('7900' in str(g.get('name')) and 'XTX' in str(g.get('name')).upper()
            and 24000 <= (g.get('total_mib') or 0) <= 24700 and (g.get('used_mib') or 0)>17000,
            f'Wrong or missing whole-card telemetry: {g}')
    free=min(24560,g['total_mib'])-g['used_mib']
    ram,commit=memory()
    row=dict(run_id=out.name,stage=stage,free_mib=free,available_gib=ram,commit_left_gib=commit,gpu=g)
    write(out/'memory.jsonl',row)
    require(status['started']==started and status['loaded'] and status['activity']['in_flight']<=1,
            'Server changed, unloaded, or another request is active')
    require(free>=1536 and ram>=6 and commit>=6, 'Memory stop threshold crossed: '+str(row))
    if free < 2048 or ram < 8 or commit < 8:
        print('CAUTION. Review memory before another start.', free, ram, commit, flush=True)
    if initial:
        require(free>=2560 and ram>=14 and commit>=12,'Insufficient post-load headroom: '+str(row))
    return row

def watched(stage, fn, seconds=300):
    future=Future()
    def task():
        try:
            future.set_result(fn())
        except BaseException as exc:
            future.set_exception(exc)
    sample(stage)
    start=time.monotonic()
    Thread(target=task,daemon=True).start()
    while not future.done():
        tick=time.monotonic()
        require(tick-start<seconds, 'Deadline exceeded: '+stage)
        sample(stage)
        time.sleep(max(0,1-(time.monotonic()-tick)))
    value=future.result()
    require(time.monotonic()-start<=seconds, 'Deadline exceeded: '+stage)
    sample(stage)
    return value

def picture(key):
    # 512 x 512, no text or answer metadata. Vary shade and arrangement by case.
    colors={'RED':(240,0,0),'BLUE':(0,0,240),'GREEN':(0,190,0),'YELLOW':(240,240,0)}
    rng=random.Random('pixels-'+key)
    order=list(itertools.permutations(colors))[rng.randrange(24)]
    rgb=[bytes(max(0,c-rng.randrange(12)) for c in colors[n]) for n in order]
    def chunk(tag,b):
        return struct.pack('>I',len(b))+tag+b+struct.pack('>I',zlib.crc32(tag+b))
    pixels=b''.join((b'\x00'+rgb[i]*256+rgb[i+1]*256)*256 for i in (0,2))
    png=b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',512,512,8,2,0,0,0))
    return png+chunk(b'IDAT',zlib.compress(pixels))+chunk(b'IEND',b''),list(order)

def document(key, rows):
    rng=random.Random('archive-'+key)
    codes=[f'{v:08d}' for v in rng.sample(range(10000000,100000000),3)]
    marks={int(rows*p):f'OFFICIAL {k} code = {v}.\n' for k,v,p in zip(
           ['ALPHA','BRAVO','CHARLIE'],codes,[.05,.5,.95])}
    data=['Archive '+digest(key.encode())[:14]+'\n']
    for i in range(rows):
        if i in marks:
            data.append(marks[i])
        data.append(f'Record {i}: route {rng.randrange(100,999)}, lot {rng.randrange(1000,9999)}, '
                    f'count {rng.randrange(10,99)}, aisle {rng.choice("ABCDEFGH")}.\n')
    data.append('Return only a JSON array of four elements. First the OFFICIAL ALPHA, BRAVO, CHARLIE '
                'codes as three separate digit strings in that order. Fourth a nested array of the '
                'four uppercase color names from the attached grid in reading order (top left, top '
                'right, bottom left, bottom right). If no image is attached use an empty array for '
                'the fourth element. No commentary.')
    return ''.join(data),codes

def fit(key,target):
    rows=round(target/24)
    for _ in range(7):
        body,codes=document(key,rows)
        n=call('/v1/messages/count_tokens',{'model':model,'max_tokens':LIMIT,
               'messages':[{'role':'user','content':body}]})['input_tokens']
        if abs(n-target)<=64:
            return body,codes,n
        rows=max(15,round(rows+(target-n)*rows/max(n-110,1)))
    raise RuntimeError('Could not calibrate text length')

def request(body,png):
    parts=[{'type':'text','text':body}]
    if png:
        parts.append({'type':'image_url','image_url':{'url':'data:image/png;base64,'+
                     base64.b64encode(png).decode()}})
    data={'model':model,'messages':[{'role':'user','content':parts if png else body}],
          'temperature':0,'reasoning_effort':'high','max_tokens':LIMIT,'stream':True,
          'stream_options':{'include_usage':True}}
    start=time.monotonic()
    with call('/v1/chat/completions',data,True) as response:
        return decode(response,start)

def decode(response,start):
    first=visible=usage=timings=finish=None
    answer=''
    done=False
    for line in response:
        if first is None and time.monotonic()-start>180:
            raise RuntimeError('First token deadline exceeded')
        if not line.startswith(b'data:'):
            continue
        raw=line[5:].strip()
        if raw==b'[DONE]':
            done=True
            break
        obj=json.loads(raw)
        require('error' not in obj,str(obj.get('error')))
        usage=obj.get('usage') or usage
        timings=obj.get('timings') or timings
        for ch in obj.get('choices',[]):
            d=ch.get('delta') or {}
            val=d.get('content') or ''
            if first is None and (val or d.get('reasoning_content')):
                first=time.monotonic()-start
            if visible is None and val:
                visible=time.monotonic()-start
            answer+=val
            finish=ch.get('finish_reason') or finish
    return dict(done=done,finish=finish,usage=usage,timings=timings,answer=answer,
                first_s=first,visible_s=visible,elapsed_s=time.monotonic()-start)

def score(r,expected,n=0,png=False):
    require(r['done'] and r['finish']=='stop' and r['first_s'] is not None and r['visible_s'] is not None,
            'Incomplete stream, no text or non-stop finish')
    require(r['first_s']<=180 and r['elapsed_s']<=240,'Response deadline failed')
    u,t=r['usage'],r['timings']
    p=u['prompt_tokens']
    require(0<u['completion_tokens']<=LIMIT and p+LIMIT+8192<=CTX,'Token budget violated')
    if n:
        require(t and t.get('predicted_per_second') and t['predicted_per_second']>0, 'Missing engine decode rate')
        extra=p-n
        require((32<=extra<=1100 if png else abs(extra)<=32),'Unexpected count delta '+str(extra))
        require(0<=t['cache_n']<=128 and t['cache_n']==u['prompt_tokens_details']['cached_tokens']
                and t['prompt_n']+t['cache_n']==p and t['prompt_per_second']>0,
                'Excess cache, inconsistent usage or missing engine timing')
    ans=r['answer'].strip()
    if ans.startswith('```') and ans.endswith('```'):
        ans=re.sub(r'^```(?:json)?\s*','',ans[:-3]).strip()
    require(json.loads(ans)==expected,'Wrong answer or format. Inspect the saved response.')

def probe(stage, body, expected, png=None, n=0, target=0):
    if png:
        (out/(stage+'.png')).write_bytes(png)
    record('REQUEST',stage=stage,target=target,text_estimate=n,text_sha256=digest(body.encode()),
           image_sha256=digest(png) if png else None,expected=expected)
    r=watched(stage,lambda:request(body,png),242)
    record('RESPONSE',stage=stage,**r)
    score(r,expected,n,bool(png))
    m=call('/metrics')
    h=call('/health')
    require(h['loaded'] and h['images']==vision and h['max_context']==CTX,'Health changed')
    require(m['engine'].get('gen')==generation and m['requests'][0]['finish']=='stop',
            'Engine generation changed or unexpected internal finish')
    require(m['requests'][0]['prompt_tokens']==r['usage']['prompt_tokens'],'Server history count disagrees')
    record('CHECKED',stage=stage,metrics=m['requests'][0])
    print('  prompt',r['usage']['prompt_tokens'],'first',round(r['first_s'],2),
          'prefill',r['timings'].get('prompt_per_second'),'decode',r['timings'].get('predicted_per_second'))

def long_case(key,target,active):
    body,codes,n=watched('count-'+key,lambda:fit(key,target))
    png,colors=picture(key) if active else (None,[])
    require(n+1100+LIMIT+8192<=CTX,'Planned request exceeds budget')
    probe(key,body,codes+[colors],png,n,target)

def after(key):
    if vision:
        img,order=picture('post-'+key)
        probe('post-'+key,'Return only a JSON array of the four uppercase grid color names in reading '
              'order, top left to bottom right.',order,img)
    probe('math-'+key,'Reply with only the integer result of 47 times 86, without commas.',4042)

def run(args):
    global started, model, vision, generation
    vision=args.arm!='A'
    events=out/'events.jsonl'
    require(events.exists() and len(events.read_text().splitlines())==1,'Start a new server and use a new ID')
    first=json.loads(events.read_text().splitlines()[0])
    require(first['helper_sha256']==digest(Path(__file__).read_bytes()), 'Helper changed')
    require(first['config_sha256']==digest((out/'config.json').read_bytes()), 'Config changed')
    ramp = getattr(args, 'targets', RAMP)
    record('CLIENT_START', targets=ramp)
    h=call('/health')
    st=call('/v1/status')
    m=call('/metrics')
    started,model,generation=st['started'],h['model'],m['engine'].get('gen')
    record('BASE',health=h,status=st,engine=m['engine'])
    require(h['status']=='ok' and h['loaded'] and h['images']==vision and h['max_context']==CTX
            and st['concurrency']['serving']==1 and not st['activity']['requests'],'Wrong server or nonempty history')
    for _ in range(5):
        sample('idle',True)
        time.sleep(1)
    for target in ramp:
        key=f'b{args.block}-{target}'
        long_case(key,target,args.arm=='C')
    after(key)
    if args.soak:
        begin=time.monotonic()
        i=0
        while i<10 or time.monotonic()-begin<1800:
            i+=1
            key=f'soak-{i:03d}'
            long_case(key,ramp[-1],True)
            after(key)
        record('SOAK_END',cycles=i,seconds=time.monotonic()-begin)
    watched('recovery',lambda:time.sleep(60),75)
    require(call('/metrics')['engine'].get('gen')==generation,'Engine changed during recovery')
    h=call('/health')
    require(h['loaded'] and h['images']==vision and h['max_context']==CTX,'Recovery health failed')
    record('CLIENT_COMPLETE',note='Review telemetry, profile, logs and Windows events before qualification.')

def main():
    global out
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('action',choices=['server','run'])
    p.add_argument('profile',help='Unique campaign label, e.g. stock01')
    p.add_argument('block',type=int,choices=[1,2,3,4])
    p.add_argument('arm',choices=list('ABC'))
    p.add_argument('--targets', type=targets, default=RAMP,
                   help='Comma-separated text targets for run. Custom ramps are exploratory.')
    p.add_argument('--terminal',type=Path)
    p.add_argument('--config',type=Path)
    args=p.parse_args()
    require(re.fullmatch('[A-Za-z0-9_-]+',args.profile),'Bad profile name')
    args.soak=args.block==4
    require(not args.soak or args.arm=='C','Block 4 is the C soak only')
    out=ROOT/'runs'/f'{args.profile}-{args.block}{args.arm}'
    print(out,flush=True)
    if args.action=='server':
        require(args.terminal and args.config,'Set --terminal and --config')
        return launch(args)
    # A repeated client invocation must not append STOP to a completed run.
    log = out / 'events.jsonl'
    require(log.is_file() and len(log.read_text().splitlines()) == 1, 'Need a fresh server and ID')
    try:
        run(args)
    except (Exception,KeyboardInterrupt) as exc:
        if out.is_dir():
            record('STOP',reason=repr(exc))
        print('STOP. End this test server with Ctrl+C in its window. Save the evidence.',file=sys.stderr)
        return 1
    return 0

if __name__=='__main__':
    sys.exit(main())
