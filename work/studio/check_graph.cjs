// Cover the final frame comparison, mobile layout, measured paths and linked city atlas.
const {chromium}=require('playwright');
const {pathToFileURL,fileURLToPath}=require('node:url');
const assert=require('node:assert').strict,fs=require('node:fs'),path=require('node:path');
const dir=path.resolve(__dirname,'../../outputs');
(async()=>{
 const browser=await chromium.launch({headless:true,executablePath:'C:/Program Files/Google/Chrome/Application/chrome.exe',
 args:['--mute-audio','--disable-background-networking','--disable-sync','--disable-extensions','--disable-component-update','--no-first-run','--disable-default-apps']});
 try {
  const context=await browser.newContext({viewport:{width:1370,height:930},colorScheme:'dark',offline:true});
  const errors=[];
  await context.route("**/*",r=>{
     const url=r.request().url();
     if(url.startsWith('file:')&&fileURLToPath(url).toLowerCase().startsWith((dir+path.sep).toLowerCase()))return r.continue();
     if(!url.startsWith('data:'))errors.push("unexpected network access "+url.slice(0,140));
     return r.abort();
  });
  const page=await context.newPage();page.setDefaultTimeout(8500);
  page.on("pageerror",e=>errors.push(e.message.slice(0,150)));
  const go=async file=>page.goto(pathToFileURL(path.join(dir,file)).href,{waitUntil:'load',timeout:17000});
  const snapshot=async id=>{
    await page.waitForTimeout(130);
    await page.screenshot({path:path.join(__dirname,id+'.png')});
    const dims=await page.evaluate(()=>[innerWidth,document.documentElement.scrollWidth]);
    assert(dims[1]<=dims[0]+1,JSON.stringify(dims));
  };
  const metrics=JSON.parse(fs.readFileSync(path.join(__dirname,'metrics.json'),'utf8'));
  await go('Start.html');
  await page.click('#chart summary');
  const scenes=['Booster into tower','Ship into tower','Booster ground','Ship ground'];
  for(const ed of ['Portable','Full']){
     await page.click('[data-edition="'+ed+'"]');
     for(const name of scenes){
       await page.selectOption('#sceneChoice',name);
       let value=metrics[ed][name];
       const label=await page.locator('#frameGraph').getAttribute('aria-label');
       assert(label.includes(ed+' '+name));
       assert(label.includes(String(value.Live.maxMs)) && label.includes(String(value.Authored.maxMs)));
       const row=await page.locator("#stats tr").filter({hasText:name}).textContent();
       assert(row.includes(value.Live.fps.toFixed(2)) && row.includes(value.Authored.fps.toFixed(2)));
       const coords=await page.evaluate(()=>{
          const c=document.getElementById('frameGraph');const g=c.getContext('2d');
          const d=g.getImageData(0,0,c.width,c.height).data;
          let green=0,gold=0;
          for(let i=0;i<d.length;i+=4){
            if(d[i+3]>120 && d[i+1]>190 && d[i]<150)green++;
            if(d[i+3]>120 && d[i]>190 && d[i+1]>129 && d[i+2]<174)gold++;
          } return [green,gold];
       });
       assert(Math.min(...coords)>65,coords.join(','));
       console.log(ed,name,value.Live.fps,value.Authored.fps,coords);
     }
  }
  await page.selectOption('#sceneChoice','Ship into tower');
  await page.locator('#motion').evaluate(el=>el.scrollIntoView());await snapshot('frameDesktop');
  await page.setViewportSize({width:375,height:840});await page.locator('#chart').evaluate(el=>el.scrollIntoView());await snapshot('frameMobile');
  await page.setViewportSize({width:1410,height:905});
  await page.locator('a[href="Roblox/Review/Paths.html"]').first().click();
  await page.locator('#runs button').nth(3).click();
  await page.selectOption('#filter','tower');
  await page.locator('#time').evaluate(el=>{el.value="5312";el.dispatchEvent(new Event('input'))});
  await page.click('#trails');
  await page.locator('#canvas').focus();await page.keyboard.press('ArrowRight');
  assert((await page.locator('#number').textContent()).includes('/ 289'));
  await page.evaluate(()=>window.scrollTo(0,0));await snapshot('frameOrbit');
  await page.locator('a[href="../../Start.html#motion"]').click();
  await page.locator('a[href="Starbase/Explore.html"]').click();
  assert.equal(await page.locator('.tile').count(),23);
  await page.locator('#units').click();
  await page.locator('[data-filter=Production]').click();
  await page.locator('#next').click();
  await page.locator('#view').evaluate(e=>e.decode());
  await page.evaluate(()=>window.scrollTo(0,0));await snapshot('frameAtlas');
  assert.deepEqual(errors,[]);
  console.log("All chart modes, tower filter and atlas integration passed.");
 }finally{await browser.close();}
})().catch(e=>{console.error(e.stack.slice(0,1000));process.exitCode=1;});
