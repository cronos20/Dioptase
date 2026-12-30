// Run with node dashboard.test.cjs. No browser, GPU or server required.
const { readFileSync } = require('node:fs');
const { join } = require('node:path');
const { runInNewContext } = require('node:vm');
const assert = require('node:assert/strict');
const html = readFileSync(join(__dirname, 'index.html'), 'utf8');
const source = html.split('<script>')[1].split('</script>')[0];
const el = {querySelectorAll: () => [], insertAdjacentHTML() {}};
const document = {querySelector: () => el, addEventListener() {}};
const api = runInNewContext(source + `
  ({assess, readLogs, validate, db, targets, checkList, commands, numbers, base,
    renderPage: i => { page=i; render() }})
`, {document, window: document, localStorage: {getItem() {return null}}});

for(let i=0;i<4;i++) api.renderPage(i);
assert.equal(api.db.cells.length, 10);
assert.equal(api.assess(api.base[2])[0], 'Reset');
assert.equal(api.targets('8192,8192'), null);
assert.equal(api.targets('512885'), null);
assert.match(api.commands(api.db.cells[0])[4][2], /--targets '8192,32751,245000,492000'/);
const run = {
  ...Object.fromEntries(api.numbers.map(k=>[k,null])),
  ...Object.fromEntries(api.checkList('C').map(([k])=>[k,'pass'])),
  id:'mock-1C', profile:'mock', block:'1', arm:'C', date:'2026-12-22',
  tuning:'mock', build:'mock', incident:'none', targets:'8192,492000',
  prefill:5800, decode:200, ttft:80, total:82, cache:0,
  prompt:492000, count:492000, actual:492258,
  idlev:2560, idler:14, idlec:12, v:2048, r:8, c:8
};
for(const [patch, expected] of [
  [{},'Pass'], [{incident:'reset'},'Reset'], [{v:1535},'Fail'],
  [{v:1536},'Review'], [{r:5.99},'Fail'], [{c:7},'Review'],
  [{idlec:11},'Fail'], [{complete:''},'Pending'], [{facts:'fail'},'Fail'],
  [{ttft:181},'Fail'], [{actual:492000},'Review'], [{cache:129},'Fail'],
  [{block:'4'},'Pending'], [{block:'4',minutes:30,cycles:10,dv:-513,dr:0},'Review']
]) assert.equal(api.assess({...run,...patch})[0],expected,JSON.stringify(patch));

const saved = {...api.db, runs:[run]};
assert.equal(api.validate(JSON.parse(JSON.stringify(saved))).runs.length,1);
assert.throws(()=>api.validate({...saved,runs:[run,run]}));
const log = [{event:'START',profile:'mock',arm:'C',block:1,utc:'2026-12-22T10:00:00Z'},
  {event:'CLIENT_START',targets:[8192,492000]},
  {event:'REQUEST',stage:'b1-492000',text_estimate:492000},
  {event:'RESPONSE',stage:'b1-492000',usage:{prompt_tokens:492258},
    timings:{prompt_per_second:5800,predicted_per_second:200,cache_n:0},first_s:80,elapsed_s:82}];
const mem=Array.from({length:5},()=>({run_id:run.id,stage:'idle',free_mib:3000,available_gib:16,commit_left_gib:14}));
assert.equal(api.assess(api.readLogs(log,mem))[0],'Pending');
assert.equal(api.assess(api.readLogs([...log,{event:'STOP'}],mem))[0],'Fail');
assert.equal(api.readLogs(log,mem).prefill,5800);
assert.equal(api.readLogs(log,mem).idlev,3000);
assert.throws(()=>api.readLogs(log,[{run_id:'other-1A'}]));
console.log('Dashboard logic checks passed');
