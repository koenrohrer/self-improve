const {chromium}=require('playwright');const {execFileSync}=require('child_process');const fs=require('fs');
(async()=>{const b=await chromium.launch();
for(const v of ['old','new']){const H=process.env.RV+'/pg-'+v;fs.rmSync(H,{recursive:true,force:true});fs.mkdirSync(H+'/.claude/rules',{recursive:true});fs.mkdirSync(H+'/.claude/self-improve',{recursive:true});fs.mkdirSync(H+'/proj');
const L=['Routes have a cost_center field (2026-11, told by user, shared with the team)','Freeze (2026-11, told by user, until March)','Staging (2026-11, found by Claude, only on staging, check: `a, check: b`)','Two (2026-11, found by Claude; check: `x`)','Bold (2026-11, told by user, ) )','Semi (2026-11, told by user; since May, check: ls)','<b>x</b> (2026-11, told by user, <img src=x onerror=alert(1)>)'];
fs.writeFileSync(H+'/.claude/rules/gw.md','<!-- managed by self-improve -->\n# gw\n\n'+L.map(x=>'- '+x).join('\n')+'\n');fs.writeFileSync(H+'/.claude/self-improve/settings.md','mode: auto\n');
const env={PATH:process.env.PATH,HOME:H,CLAUDE_PLUGIN_ROOT:process.env.RV+'/'+v+'/plugin',LANG:'C.UTF-8'};const si=(a,i)=>execFileSync('bash',[process.env.RV+'/'+v+'/plugin/hooks/si.sh',...a],{env,cwd:H+'/proj',input:i||''}).toString();
si(['page',H+'/proj']);const c=await b.newContext();await c.addInitScript("window.__c=[];Object.defineProperty(navigator,'clipboard',{configurable:true,value:{writeText:t=>{window.__c.push(t);return Promise.resolve()}}})");const p=await c.newPage();const er=[];p.on('pageerror',e=>er.push(e.message));p.on('console',m=>m.type()=='error'&&er.push(m.text()));
await p.goto('file://'+H+'/.claude/self-improve/notes.html');await p.waitForTimeout(200);
console.log('==',v,await p.$$eval('.row-fact',x=>x.map(y=>y.textContent)),er);
await p.click('.row .row-sum');await p.click('.row button:text-is("Change")');const ta=p.locator('.row textarea').first();console.log('editor:',await ta.inputValue());await ta.fill((await ta.inputValue()).replace('cost_center','team_code'));
console.log((await p.$$eval('button',x=>x.filter(y=>y.offsetParent).map(y=>y.textContent))).join('|'));
await p.locator('.row button').filter({hasText:/^(Keep|Done|Save|OK|Use)/}).first().click().catch(e=>console.log(e.message.slice(0,100)));
const cp=p.locator('button:text-matches("^Copy")');console.log(await cp.allTextContents());for(const x of await cp.all()){if(await x.isVisible()){await x.click();}}
const t=(await p.evaluate('window.__c')).find(x=>x.startsWith('Save these'));console.log(t);
if(t){si(['prompt'],JSON.stringify({session_id:'s',cwd:H+'/proj',hook_event_name:'UserPromptSubmit',prompt:t}));console.log(fs.readFileSync(H+'/.claude/rules/gw.md','utf8'))}}
await b.close()})()
