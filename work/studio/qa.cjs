// Offline rendering and control checks on the local project pages.
const {chromium}=require('playwright');
const {pathToFileURL,fileURLToPath}=require('node:url');
const assert=require('node:assert').strict,fs=require('node:fs'),path=require('node:path');
const dir=path.resolve(__dirname,"../../outputs");
(async()=>{
 const browser=await chromium.launch({headless:true,executablePath:'C:/Program Files/Google/Chrome/Application/chrome.exe',
 args:['--mute-audio','--disable-background-networking','--disable-sync','--disable-extensions','--disable-component-update','--no-first-run','--disable-default-apps']});
 try {
 const context=await browser.newContext({viewport:{width:1450,height:945},colorScheme:'dark',offline:true}); 
 const errors=[];
 await context.route('**/*',route=>{
    const url=route.request().url();
    if(url.startsWith('file:')&&fileURLToPath(url).toLowerCase().startsWith((dir+path.sep).toLowerCase()))return route.continue();
    if(!url.startsWith('data:'))errors.push('unexpected resource '+url.slice(0,120));
    return route.abort();
 });
 const page=await context.newPage();page.setDefaultTimeout(6800);
 page.on('pageerror',e=>{console.log('PAGE ERROR',e.message.slice(0,280));errors.push(e.message.slice(0,280));});
 page.on('console',m=>{if(m.type()==='error')console.log("PAGE",m.text().slice(0,300))});
 const go=async name=>await page.goto(pathToFileURL(path.join(dir,name)).href,{waitUntil:'load',timeout:18000});
 const dims=async()=>await page.evaluate(()=>[innerWidth,document.documentElement.scrollWidth,document.documentElement.scrollHeight]);
 const screen=async(name)=>{await page.waitForTimeout(110);console.log(name,await dims());await page.screenshot({path:path.resolve(__dirname,name+".png")});};
 const actual=async id=>await page.locator(id).evaluate(img=>img.decode().then(()=>img.naturalWidth));
 await go('Start.html');
 await screen('desktopIndex');
 for(const width of [330,387,720,900,960,1080,1170,1279,1280,1400,1590,1920]){
   await page.setViewportSize({width,height:908});
   const [screenWidth,docWidth]=await dims();
   assert(docWidth<=screenWidth+1,'Overflow at '+width);
   const [player,holder]=await page.locator('#filmPlayer').evaluate(v=>[v.clientHeight,v.parentElement.clientHeight]);
   assert(holder-player<10,'Unwanted empty space at '+width+' px: '+(holder-player));
 }
 await page.setViewportSize({width:1450,height:916});
 for(const ix of ['0','4','3','1','2']){
   await page.click('[data-film="'+ix+'"]');
   const it=page.locator('#filmPlayer');
   await it.evaluate(v=>{v.muted=true;});
   await page.waitForFunction(()=>document.getElementById('filmPlayer').readyState>0);
   const [duration,width,height]=await it.evaluate(v=>[v.duration,v.videoWidth,v.videoHeight]);
   console.log('video',ix,duration,width,height);
   assert(width>=1500&&height>=720&&duration>10);
   if(ix==='4')assert(Math.abs(duration-54.5)<.1);
   if(ix==='0')assert(Math.abs(duration-262)<.1);
   const ratio=await it.evaluate(v=>{const r=v.getBoundingClientRect();return r.width/r.height});
   assert(Math.abs(ratio-width/height)<.02,'Mismatched video frame '+ix+' '+ratio+' vs '+width+'/'+height);
   const cells=page.locator('.chapter');const n=await cells.count();
   assert.equal(n,[12,8,9,10,8][Number(ix)]);
   for(let j=0;j<n;j++){
     await cells.nth(j).click();
     await page.waitForFunction(()=>{let v=document.getElementById('filmPlayer');return !v.seeking&&v.readyState>=2});
     await page.waitForTimeout(74);assert.equal(await cells.nth(j).getAttribute('aria-current'),'true');
     await it.evaluate(v=>v.pause());
   }
 }
 for(const ed of ['Portable','Full']){
   await page.click('[data-edition="'+ed+'"]');
   assert.equal(await page.locator('#stats tr').count(),4);
   console.log(ed,await page.locator('#stats tr').first().textContent());
 }
 await page.locator('#motion').evaluate(el=>el.scrollIntoView());await screen("desktopPerformance");
 const arts=page.locator('#arts button');
 let images=0;
 for(let i=0;i<await arts.count();i++){
   await arts.nth(i).click();
   await page.locator('#art').scrollIntoViewIfNeeded();
   const n=Number((await page.locator('#count').textContent()).split('/')[1]);
   for(let j=0;j<n;j++){
    if(j)await page.click('#next');
    const width=await actual('#art');assert(width>500);
    images++;
   }
   await page.click('#next');
   assert.match(await page.locator('#count').textContent(),/^01/);
   await page.click('#prev');
 }
 console.log("Inspected",images,'gallery images.');
 for(const view of ['Walk','Fly']){
  await page.click('[data-view="'+view+'"]');
  for(let j=0;j<9;j++){
    await page.locator('#places button').nth(j).click();const w=await actual('#spot');assert(w>800);
  }
 }
 await page.locator('#city').evaluate(el=>el.scrollIntoView());await screen("desktopPlaces");
 await page.setViewportSize({width:387,height:841});
 await page.evaluate(()=>window.scrollTo(0,0));await screen('phoneIndex');
 await page.locator('#motion').evaluate(el=>el.scrollIntoView());await screen('phonePerf');
 let d=await dims();assert(d[1]<=d[0]+1);
 await go('Roblox/Review/OnBoard.html');
 await screen('phoneRide');d=await dims();assert(d[1]<=d[0]+1);
 const slides=Number((await page.locator('#count').textContent()).split('/')[1]);
 assert.equal(slides,33);
 for(let i=0;i<slides;i++){
   const width=await actual('#photo');assert(width>1000);
   assert.equal(Number((await page.locator('#count').textContent()).split('/')[0]),i+1);
   if(i===5)await page.setViewportSize({width:1420,height:925});
   if(i===7)await screen('desktopRide');
   await page.locator('#next').click();
 }
 for(const b of await page.locator('nav button').all()){
   await b.click();assert.equal(await b.getAttribute('aria-pressed'),'true');
   for(const im of await page.locator('#strip img').all())await im.evaluate(i=>i.decode());
 }
 await page.setViewportSize({width:1440,height:956});
 await go('Roblox/Review/Paths.html');
 await screen("desktopTrails");
 const runs=page.locator("#runs button");
 assert.equal(await runs.count(),6);
 for(let j=0;j<6;j++){
   await runs.nth(j).click();
   const title=await page.locator('#title').textContent();
   await page.click('[data-view=top]');
   await page.click('#trails');
   await page.selectOption('#filter','large');
   await page.click('[data-view=side]');
   await page.click('[data-view=orbit]');
   if(j===2){await page.click('#trails');await screen('towerPaths');}
   await page.selectOption('#filter','all');
   await page.locator("#time").evaluate(el=>{el.value="510";el.dispatchEvent(new Event('input'))});
   await page.click('#go');await page.waitForTimeout(300);await page.click('#go');
   assert((await page.locator('#time').inputValue())>550);
   await page.locator("#time").evaluate(el=>{el.value=el.max;el.dispatchEvent(new Event('input'))});
   const particles=await page.locator('#number').textContent();
   console.log(title,particles,await page.locator("#range").textContent());
   const [n,t]=particles.replaceAll(',','').split(' / ');
   assert(Math.abs(parseInt(n)-parseInt(t))<4);
 }
 await page.setViewportSize({width:390,height:856});await runs.first().click();
 await page.locator('#time').evaluate(el=>{el.value="2500";el.dispatchEvent(new Event('input'))});
 await page.evaluate(()=>window.scrollTo(0,0));await screen("phoneTrails");
 d=await dims();assert(d[1]<=d[0]+1);
 for(const size of [[768,940],[960,820],[1170,864],[330,725]]){
   await page.setViewportSize({width:size[0],height:size[1]});d=await dims();console.log('size',d);assert(d[1]<=d[0]+1);
 }
 assert.deepEqual(errors,[]);console.log('Offline pages passed.');
 } finally {await browser.close();}
})().catch(e=>{console.error(e.stack.slice(0,820));process.exitCode=1;});
