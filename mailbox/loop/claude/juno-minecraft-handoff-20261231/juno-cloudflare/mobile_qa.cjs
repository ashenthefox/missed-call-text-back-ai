const { chromium } = require('playwright');
const readline=require('node:readline');
const rl=readline.createInterface({input:process.stdin,output:process.stdout});
rl.once('line',async token=>{rl.close();const browser=await chromium.launch({executablePath:'/usr/bin/chromium',headless:true,args:['--no-sandbox']});try {
 const ctx=await browser.newContext({viewport:{width:393,height:852},deviceScaleFactor:3,isMobile:true,hasTouch:true});
 const page=await ctx.newPage();let errors=[];page.on('pageerror',e=>errors.push(e.message));
 await page.goto('https://juno-native-mobile.ashenthefox-work.workers.dev/#'+token,{waitUntil:'domcontentloaded',timeout:25000});
 await page.waitForFunction(()=>document.getElementById('status')?.textContent.startsWith('LIVE'),{},{timeout:90000});
 await page.waitForFunction(()=>document.getElementById('frame')?.naturalWidth>0,{},{timeout:15000});
 const out=await page.evaluate(()=>({status:document.getElementById('status').textContent,imageWidth:document.getElementById('frame').naturalWidth,viewport:[innerWidth,innerHeight],horizontalOverflow:document.documentElement.scrollWidth>innerWidth,secretRemoved:!location.hash}));
 console.log(JSON.stringify({mobile:out,pageErrors:errors}));
 if(out.horizontalOverflow||!out.secretRemoved||errors.length)throw Error('mobile QA failed');
 await page.locator('#menu').click();if(!await page.locator('.panel').isVisible())throw Error('feedback menu failed');await page.locator('#resume').click();console.log('PASS feedback menu');
}finally{await browser.close()}}).on('error',e=>{console.error(e);process.exitCode=1})
