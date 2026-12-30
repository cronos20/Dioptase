"""Offline checks. No requests, tuning or model load. All test files are temporary."""
import base64, io, json, re, tempfile, time, unittest, zlib
from pathlib import Path
from unittest.mock import patch
from types import SimpleNamespace
import dioptase as d
import report

def count(s):
    return 110+25*s.count('Record ')

def fake(path,data=None,stream=False):
    global last
    if path=='/health':
        return dict(loaded=True,status='ok',max_context=d.CTX,images=d.vision,model='mock')
    if path=='/v1/status':
        return dict(started=1,loaded=True,concurrency={'serving':1},activity={'requests':0,'in_flight':0},
                    machine={'gpu':dict(name='RX 7900 XTX',total_mib=24560,used_mib=21000)})
    if path=='/metrics':
        return dict(engine={'gen':1},requests=[{'finish':'stop','prompt_tokens':last}])
    content=data['messages'][0]['content']
    if path=='/v1/messages/count_tokens':
        return dict(input_tokens=count(content))
    assert path=='/v1/chat/completions' and stream
    colors=[]
    if isinstance(content,list):
        png=base64.b64decode(content[1]['image_url']['url'].split(',')[1])
        content=content[0]['text']
        pixels=zlib.decompress(png[41:-16])
        for y in (0,256):
            for x in (0,256):
                i=1537*y+1+x*3
                colors.append({(True,False,False):'RED',(True,True,False):'YELLOW',
                    (False,True,False):'GREEN',(False,False,True):'BLUE'}[tuple(c>128 for c in pixels[i:i+3])])
    codes=re.findall(r'code = (\d+)',content)
    expected=codes+[colors] if codes else colors or 4042
    last=count(content)+(258 if colors else 0)
    chunks=[{'choices':[{'delta':{'reasoning_content':'mock'}}]},
            {'choices':[{'delta':{'content':json.dumps(expected)},'finish_reason':'stop'}],
             'timings':{'cache_n':0,'prompt_n':last,'prompt_per_second':5800,'predicted_per_second':201}},
            {'choices':[],'usage':{'prompt_tokens':last,'completion_tokens':105,'prompt_tokens_details':{'cached_tokens':0}}}]
    return io.BytesIO(b''.join(b'data: '+json.dumps(x).encode()+b'\n\n' for x in chunks)+b'data: [DONE]\n\n')

class Suite(unittest.TestCase):
    def test_targets(self):
        import argparse
        self.assertEqual(d.targets('8192,492000'), (8192,492000))
        for value in ['-1', 'abc', '8192,8192', '492000,8192', '512885']:
            with self.assertRaises(argparse.ArgumentTypeError):
                d.targets(value)

    def test_rejections(self):
        r=d.decode(fake('/v1/chat/completions',{'messages':[{'content':'sum'}]},True),time.monotonic())
        d.score(r,4042,110)
        for update in [dict(done=False),dict(finish='length'),dict(answer='42'),dict(first_s=181)]:
            with self.assertRaises(RuntimeError):
                d.score(dict(r,**update),4042,110)
        with self.assertRaises(RuntimeError):
            d.score(r,4042,110,True)
        r['timings']['cache_n']=200
        with self.assertRaises(RuntimeError):
            d.score(r,4042,110)
    def test_memory(self):
        with tempfile.TemporaryDirectory() as tmp,patch.object(d,'call',fake),patch.object(d,'memory',lambda:(5.0,15.0)):
            d.out=Path(tmp)
            d.started=1
            with self.assertRaisesRegex(RuntimeError,'Memory stop'):
                d.sample('low')
    def test_matrix(self):
        global last
        last=0
        with tempfile.TemporaryDirectory() as tmp,patch.object(d,'call',fake),patch.object(d,'memory',lambda:(16,16)), \
                patch.object(d,'watched',lambda stage,fn,seconds=300: None if stage=='recovery' else fn()), \
                patch.object(d.time,'sleep',lambda n:None),patch.object(report,'__file__',str(Path(tmp)/'report.py')), \
                patch('sys.stdout',new_callable=io.StringIO) as output:
            for block in (1,2,3):
                for arm in 'ABC':
                    d.out=Path(tmp)/'runs'/f'test-{block}{arm}'
                    d.out.mkdir(parents=True)
                    (d.out/'config.json').write_bytes(b'{}')
                    d.record('START',source_sha256='mock',server_sha256='mock',python='mock',config_sha256=d.digest(b'{}'),helper_sha256=d.digest(Path(d.__file__).read_bytes()))
                    d.run(SimpleNamespace(arm=arm,block=block,soak=False))
            d.out=Path(tmp)/'runs'/'test-4C'
            d.out.mkdir(parents=True)
            (d.out/'config.json').write_bytes(b'{}')
            d.record('START',source_sha256='mock',server_sha256='mock',python='mock',config_sha256=d.digest(b'{}'),helper_sha256=d.digest(Path(d.__file__).read_bytes()))
            real_clock=time.monotonic
            # Switch the soak clock only between cycles so individual requests keep their true timing.
            def simulated_clock():
                return real_clock()+1900*int('CHECKED math-soak-010' in output.getvalue())
            with patch.object(d.time,'monotonic',simulated_clock):
                d.run(SimpleNamespace(arm='C',block=4,soak=True))
            self.assertIn('SOAK_END',output.getvalue())
            report.report('test')
            self.assertEqual(output.getvalue().count('median paired prefill'),2)
            self.assertEqual(output.getvalue().count('client complete'),10)
if __name__=='__main__':
    unittest.main()
