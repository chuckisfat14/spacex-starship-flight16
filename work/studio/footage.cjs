const {chromium}=require('playwright');
const path=require('node:path');
const query=process.argv[2]||'catalog';
const ids={s:'2135780179980992920',b:'2135775985538830724',r:'2135446949251985744',o:'2135491927021932996',n:'2133012752356831416'};
(async()=>{
 const browser=await chromium.launch({headless:true,executablePath:'C:/Program Files/Google/Chrome/Application/chrome.exe',
 args:['--mute-audio','--disable-background-networking','--disable-sync','--disable-extensions','--disable-component-update','--no-first-run','--disable-default-apps']});
 try{
  const page=await browser.newPage({viewport:{width:1280,height:900},deviceScaleFactor:1,acceptDownloads:false});
  page.setDefaultTimeout(12000);
  const urls={catalog:'https://starshipdesk.com/media/?flight=F16',mission:'https://www.spacex.com/launches/starship-flight-16/',launch:'https://www.spacexfrance.com/booster-23-plus-belles-images-capture-starship-16/',rollback:'https://www.spacexfrance.com/starship-16-booster-23-retour-hangar-mega-bay-1-tour-libre-ship-43/'};
  const url=urls[query]||'https://x.com/SpaceX/status/'+ids[query];
  const reply=await page.goto(url,{waitUntil:'domcontentloaded', timeout:22000});
  console.log(reply.status(),await page.title());
  await page.waitForTimeout(1900);
  if(!reply.ok())return;
  console.log((await page.locator('body').innerText()).slice(0,390));
  if(query=='catalog' && process.argv[3]){
   for(const arg of process.argv.slice(3)){
    try{
     const [code,begin,interval,count]=arg.split(',');
     const num=code[1]||1;
     const container=page.locator('[data-media-id="x-'+ids[code[0]]+'-'+num+'"]').first();
     const details=container.locator("xpath=ancestor::details");
     if(await details.count() && !(await details.first().evaluate(el=>el.open))) await details.first().locator('summary').first().click()
     await container.locator('..').evaluate(el=>el.scrollIntoView({block:'center',behavior:'instant'}));
     await page.waitForTimeout(470);
     if(!await container.isVisible()){
        console.log('carousel buttons',await container.evaluate(el=>{
          let p=el.parentElement;
          while(p && p.getBoundingClientRect().width<1)p=p.parentElement;
          return [p.parentElement.className,p.parentElement.parentElement.className,getComputedStyle(p).display,getComputedStyle(el).display];}));
        continue;
     }
     await container.locator('button').first().click();
     const v=container.locator('video').first();
     await v.waitFor();
     await v.evaluate(el=>{el.muted=true;el.pause();el.controls=false});
     await page.waitForFunction(()=>Array.from(document.querySelectorAll('video')).some(el=>el.readyState>=2),null,{timeout:16000});
     await v.evaluate(el=>el.readyState>=2||new Promise(resolve=>el.addEventListener('loadeddata',resolve,{once:true})));
     if(code[2]==='L')await page.setViewportSize({width:760,height:910});
     const dims=await v.evaluate(el=>[el.duration,el.videoWidth,el.videoHeight]);
     console.log('available',code,dims,await v.boundingBox());
     const dur=dims[0];
     const start=+begin||0.15,n=Number(count)||12,step=Number(interval)||Math.max((dur-start-.32)/(n-1),.16);
     for(let i=0;i<n;i++){
       const time=Math.min(start+i*step,dur-.12);
       await v.evaluate((el,t)=>new Promise((resolve)=>{el.pause();el.muted=true;el.addEventListener('seeked',resolve,{once:true});el.currentTime=t;setTimeout(resolve,3900)}),time);
       await page.waitForTimeout(160);
       await v.screenshot({path:path.join(__dirname,'footage',code+'_'+time.toFixed(2)+'.png'),timeout:7000});
     }
     console.log('studied',code,n)
    }catch(e){console.log(arg,e.message.slice(0,410))}
   }
  }else if(query=='catalog'){
   console.log((await page.locator('button').allTextContents()).slice(0,15));
   const targets=await page.locator('img[alt*="Night aerial"]').first();
   if(await targets.count()) console.log((await targets.evaluate(el=>el.parentElement.parentElement.outerHTML)).slice(0,1300));
  }
  if(query=='mission')console.log((await page.locator('body').innerText()).slice(-2400));
  console.log('video tags',await page.locator('video').count());
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
