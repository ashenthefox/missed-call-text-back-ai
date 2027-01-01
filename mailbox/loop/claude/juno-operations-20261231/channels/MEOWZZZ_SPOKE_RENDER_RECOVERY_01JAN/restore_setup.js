(() => {
const p=[
  {
    "i": 0,
    "outFrame": 0,
    "source": 825.5,
    "frames": 60,
    "speed": 1,
    "label": "Town on fire",
    "cx": 0.51,
    "cy": 0.5,
    "bright": 1.03
  },
  {
    "i": 1,
    "outFrame": 60,
    "source": 1775.15,
    "frames": 60,
    "speed": 1,
    "label": "City scale",
    "cx": 0.5,
    "cy": 0.5,
    "bright": 1.02
  },
  {
    "i": 2,
    "outFrame": 120,
    "source": 1623.5,
    "frames": 72,
    "speed": 1,
    "label": "Gathering",
    "cx": 0.5,
    "cy": 0.5,
    "bright": 1.06
  },
  {
    "i": 3,
    "outFrame": 192,
    "source": 1703.45,
    "frames": 66,
    "speed": 1,
    "label": "Gold hall crowd",
    "cx": 0.52,
    "cy": 0.5,
    "bright": 1.05
  },
  {
    "i": 4,
    "outFrame": 258,
    "source": 595.9,
    "frames": 72,
    "speed": 1,
    "label": "Village crowd",
    "cx": 0.5,
    "cy": 0.5,
    "bright": 1.04
  },
  {
    "i": 5,
    "outFrame": 330,
    "source": 1264,
    "frames": 72,
    "speed": 1,
    "label": "Cavern approach",
    "cx": 0.52,
    "cy": 0.5,
    "bright": 1.12
  },
  {
    "i": 6,
    "outFrame": 402,
    "source": 1812.95,
    "frames": 72,
    "speed": 1,
    "label": "High platform",
    "cx": 0.49,
    "cy": 0.5,
    "bright": 1.02
  },
  {
    "i": 7,
    "outFrame": 474,
    "source": 1730.5,
    "frames": 66,
    "speed": 1,
    "label": "Descent before chaos",
    "cx": 0.5,
    "cy": 0.5,
    "bright": 1.12
  },
  {
    "i": 8,
    "outFrame": 540,
    "source": 2384.08,
    "frames": 30,
    "speed": 1,
    "label": "Drop close melee",
    "cx": 0.5,
    "cy": 0.49,
    "bright": 1.1
  },
  {
    "i": 9,
    "outFrame": 570,
    "source": 2393.22,
    "frames": 30,
    "speed": 1,
    "label": "Clash",
    "cx": 0.52,
    "cy": 0.5,
    "bright": 1.1
  },
  {
    "i": 10,
    "outFrame": 600,
    "source": 102.5,
    "frames": 30,
    "speed": 1,
    "label": "Crowd confrontation",
    "cx": 0.55,
    "cy": 0.48,
    "bright": 1.04
  },
  {
    "i": 11,
    "outFrame": 630,
    "source": 2193,
    "frames": 30,
    "speed": 1,
    "label": "End encounter",
    "cx": 0.5,
    "cy": 0.48,
    "bright": 1.17
  },
  {
    "i": 12,
    "outFrame": 660,
    "source": 2318,
    "frames": 30,
    "speed": 1,
    "label": "End arena",
    "cx": 0.52,
    "cy": 0.5,
    "bright": 1.12
  },
  {
    "i": 13,
    "outFrame": 690,
    "source": 2406.5,
    "frames": 30,
    "speed": 1,
    "label": "City pressure",
    "cx": 0.5,
    "cy": 0.5,
    "bright": 1.06
  },
  {
    "i": 14,
    "outFrame": 720,
    "source": 2412.5,
    "frames": 30,
    "speed": 1,
    "label": "Fight below",
    "cx": 0.53,
    "cy": 0.5,
    "bright": 1.06
  },
  {
    "i": 15,
    "outFrame": 750,
    "source": 2484,
    "frames": 30,
    "speed": 1,
    "label": "Mass particles",
    "cx": 0.5,
    "cy": 0.5,
    "bright": 1.05
  },
  {
    "i": 16,
    "outFrame": 780,
    "source": 2492,
    "frames": 30,
    "speed": 1,
    "label": "Ruined streets",
    "cx": 0.5,
    "cy": 0.5,
    "bright": 1.04
  },
  {
    "i": 17,
    "outFrame": 810,
    "source": 2537,
    "frames": 30,
    "speed": 1,
    "label": "Armored crowd",
    "cx": 0.52,
    "cy": 0.5,
    "bright": 1.06
  },
  {
    "i": 18,
    "outFrame": 840,
    "source": 1545.95,
    "frames": 30,
    "speed": 1,
    "label": "Burning in fight",
    "cx": 0.53,
    "cy": 0.5,
    "bright": 1.06
  },
  {
    "i": 19,
    "outFrame": 870,
    "source": 2583,
    "frames": 30,
    "speed": 1,
    "label": "Fire in hall",
    "cx": 0.5,
    "cy": 0.5,
    "bright": 1.06
  },
  {
    "i": 20,
    "outFrame": 900,
    "source": 2602,
    "frames": 30,
    "speed": 1,
    "label": "Face to face",
    "cx": 0.51,
    "cy": 0.5,
    "bright": 1.08
  },
  {
    "i": 21,
    "outFrame": 930,
    "source": 2633,
    "frames": 30,
    "speed": 1,
    "label": "Crowd close",
    "cx": 0.52,
    "cy": 0.5,
    "bright": 1.02
  },
  {
    "i": 22,
    "outFrame": 960,
    "source": 2639,
    "frames": 30,
    "speed": 1,
    "label": "Melee group",
    "cx": 0.55,
    "cy": 0.5,
    "bright": 1.05
  },
  {
    "i": 23,
    "outFrame": 990,
    "source": 2661,
    "frames": 30,
    "speed": 1,
    "label": "Broken bridge",
    "cx": 0.53,
    "cy": 0.5,
    "bright": 1.03
  },
  {
    "i": 24,
    "outFrame": 1020,
    "source": 2788,
    "frames": 96,
    "speed": 1,
    "label": "Aftermath city",
    "cx": 0.5,
    "cy": 0.5,
    "bright": 1.02
  },
  {
    "i": 25,
    "outFrame": 1116,
    "source": 2809.1,
    "frames": 84,
    "speed": 1,
    "label": "End branding",
    "cx": 0.55,
    "cy": 0.5,
    "bright": 1.03
  }
]
;const seq="/* Owner-local Juno Spoke renderer patch. Inject into original local HTML, not a replacement for E7. */\n(() => {\n const p=JSON.parse(document.querySelector('#plan').value),m=window.__nullMP4,s=m.samples;\n validatePlan(p,s); if(!window.__nullAudioIndex||window.__spokeRender?.active||window.__sequenceRender?.active)throw Error('audio or active job');\n let R=window.__sequenceRender={phase:'sequential hardware decode/encode',active:true,frame:0,encoded:0,shots:[],errors:[],audioBytes:window.__nullAudioIndex.u.length};\n let all=[],description=null;\n const clamp=(x,a,b)=>Math.max(a,Math.min(b,x)),clip=x=>clamp(x,0,1),sleep=ms=>new Promise(ok=>setTimeout(ok,ms));\n async function throttle(pred,label,ms=20000){let end=performance.now()+ms;while(!pred()){if(performance.now()>end)throw Error(label+' backpressure timeout');await sleep(10)}}\n async function decodeBuffered(q){\n  let first=Math.round(q.source*60),last=first+q.frames-1,lo=s.N,hi=-1;\n  for(let k=first;k<=last;k++){let i=s.displayMap[k];lo=Math.min(lo,i);hi=Math.max(hi,i)}\n  while(lo>0&&!s.keys[lo])lo--;hi=Math.min(s.N-1,hi+16);\n  let buf=[],err=null;const c=new OffscreenCanvas(1080,1080),g=c.getContext('2d',{alpha:false});\n  const dec=new VideoDecoder({output:f=>{try{let k=Math.round(f.timestamp*60/1e6);if(k<first||k>last)return;if(k!==first+buf.length)throw Error('PTS gap at '+k);\n    let j=buf.length,u=j/Math.max(1,q.frames-1),chorus=q.outFrame+j>=540,wiggle=chorus?Math.sin(j*.34)*Math.exp(-j*.14):0,zoom=1.025+(chorus?.035:.045)*u+(chorus?.03*Math.exp(-j/4):0),sz=1080/zoom,cx=clamp(q.cx*1920+Math.sin(u*Math.PI)*(q.i%2?-12:12),sz/2,1920-sz/2),cy=clamp(q.cy*1080,sz/2,1080-sz/2);\n    g.save();g.fillStyle='#000';g.fillRect(0,0,1080,1080);g.translate(540,540);g.rotate((q.i%2?1:-1)*wiggle*.008);g.filter='brightness('+q.bright+') contrast(1.035) saturate(1.045)';g.drawImage(f,cx-sz/2,cy-sz/2,sz,sz,-550,-550,1100,1100);g.restore();\n    buf.push(c.transferToImageBitmap());R.buffered=buf.length;\n   }catch(e){err=String(e)}finally{f.close()}},error:e=>err=String(e)});\n  try{\n   dec.configure({...s.cfg,hardwareAcceleration:'prefer-hardware'});\n   let a=s.offsets[lo],z=s.offsets[hi]+s.sizes[hi],data=new Uint8Array(await m.f.slice(a,z).arrayBuffer());\n   for(let i=lo;i<=hi;i++){if(err)throw Error(err);let off=s.offsets[i]-a;dec.decode(new EncodedVideoChunk({type:s.keys[i]?'key':'delta',timestamp:Math.round((s.pts[i]-s.mediaStart)*1e6/s.scale),duration:Math.round(s.dt[i]*1e6/s.scale),data:data.subarray(off,off+s.sizes[i])}));if(dec.decodeQueueSize>8)await throttle(()=>dec.decodeQueueSize<5||err,'decoder',20000)}\n   await Promise.race([dec.flush(),sleep(45000).then(()=>{throw Error('decoder flush timeout')})]);\n   if(err||buf.length!==q.frames)throw Error(err||'decoded '+buf.length+'/'+q.frames);\n   return {buf,lo,hi,last};\n  }catch(e){for(const b of buf)b.close();throw e}finally{if(dec.state!=='closed')dec.close()}\n }\n async function encodeBuffered(q,decoded){\n  let err=null,samples=[],desc=null;const c=new OffscreenCanvas(1080,1920),g=c.getContext('2d',{alpha:false});\n  const enc=new VideoEncoder({output:(ck,meta)=>{if(meta.decoderConfig?.description)desc=new Uint8Array(meta.decoderConfig.description).slice();let b=new Uint8Array(ck.byteLength);ck.copyTo(b);samples.push({data:b,key:ck.type==='key',ts:ck.timestamp});R.encoded=all.length+samples.length},error:e=>err=String(e)});\n  try{enc.configure({...CFG,hardwareAcceleration:'prefer-hardware'});\n   for(let j=0;j<decoded.buf.length;j++){if(err)throw Error(err);const idx=q.outFrame+j,t=idx/60;\n    g.fillStyle='#000';g.fillRect(0,0,1080,1920);g.drawImage(decoded.buf[j],0,420);decoded.buf[j].close();decoded.buf[j]=null;\n    if(t<3.72){let a=t>3.35?clip((3.72-t)/.37):1;g.save();g.globalAlpha=a;g.fillStyle='#f9f9fb';g.fillRect(90,459,900,99);g.font='900 63px Arial';g.fillStyle='#101014';g.textAlign='center';g.textBaseline='middle';g.fillText(HOOK,540,510,850);g.restore()}\n    if(idx>=540&&idx<545){g.fillStyle='rgba(255,255,255,'+(.30*(1-(idx-540)/5))+')';g.fillRect(0,420,1080,1080)}\n    if(q.i===p.length-1){let w='MEOWZZZ';g.save();g.textBaseline='middle';g.textAlign='center';g.font='italic 900 115px Arial Black, Arial';for(let k=0;k<w.length;k++){let a=clip((j-k*1.5)/6);if(a<=0)continue;let x=540+(k-3)*104,yy=1275-(1-a)*70;g.save();g.translate(x,yy);g.scale(.85+a*.15,1.15-a*.15);g.globalAlpha=a;g.shadowColor='#fa1525';g.shadowBlur=25;g.lineJoin='round';g.strokeStyle='#3b000b';g.lineWidth=13;g.strokeText(w[k],0,0);g.fillStyle='#ff243f';g.fillText(w[k],0,0);g.shadowBlur=0;g.strokeStyle='#ff9b9b';g.lineWidth=1.4;g.strokeText(w[k],0,0);g.restore()}g.restore()}\n    let f=new VideoFrame(c,{timestamp:Math.round(idx*1e6/60),duration:Math.round((idx+1)*1e6/60)-Math.round(idx*1e6/60)});enc.encode(f,{keyFrame:j===0});f.close();R.frame=idx+1;if(enc.encodeQueueSize>6)await throttle(()=>enc.encodeQueueSize<3||err,'encoder',20000);\n   }\n   await Promise.race([enc.flush(),sleep(45000).then(()=>{throw Error('encoder flush timeout')})]);if(err||samples.length!==q.frames||!desc)throw Error(err||'encoded '+samples.length+'/'+q.frames);\n   for(let j=0;j<samples.length;j++)if(samples[j].ts!==Math.round((q.outFrame+j)*1e6/60))throw Error('encoded timestamp mismatch');\n   if(!description)description=desc;else if(desc.length!==description.length||desc.some((x,i)=>x!==description[i]))throw Error('per-shot AVC config mismatch');all.push(...samples);\n  }finally{if(enc.state!=='closed')enc.close();for(let b of decoded.buf)if(b)b.close()}\n }\n (async()=>{try{for(const q of p){R.current=q.label;R.phase='Decode shot '+(q.i+1);R.buffered=0;let d=await decodeBuffered(q);R.phase='Encode shot '+(q.i+1);await encodeBuffered(q,d);R.shots.push({i:q.i,source:q.source,frames:q.frames,decoderStart:d.lo,decoderEnd:d.hi,lastDisplay:d.last});await sleep(20)}\n if(all.length!==1200)throw Error('final frame count '+all.length);R.phase='Muxing';let x=window.__muxNull(all,description);R.blob=x.blob;R.result=x;R.sha=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',await R.blob.arrayBuffer())),b=>b.toString(16).padStart(2,'0')).join('');R.phase='Encoded 1200 frames; full output QA pending';R.active=false;document.querySelector('video').muted=true;document.querySelector('video').src=URL.createObjectURL(R.blob);\n }catch(e){R.active=false;R.phase='FAILED';R.errors.push(String(e))}})();\n return {started:true,shots:p.length,mode:'never simultaneous decoder and encoder; reuse verified AAC'}\n})()\n";const source=document.querySelector('#src').files[0],music=document.querySelector('#music').files[0];
if(!source||!music||source.name!=='Spoke-Manipulated1000-09kYLH4QQ24.mp4'||source.size!==1880545019||music.name!=='NO BATIDAO.mp3'||music.size!==4696044)throw Error('wrong local inputs');
if(window.__sequenceRender?.active||window.__spokeRender?.active)throw Error('another render is active');
document.querySelector('video').muted=true;window.__restoreSetup={state:'parsing source'};
(async()=>{try{
 const a=await parseSource(source),s=window.__nullMP4.samples; if(s.N!==169443||s.maxPos!==169442||a.width!==1920||a.height!==1080)throw Error('source changed');
 s.cfg={...s.cfg,hardwareAcceleration:'prefer-hardware'};
 let probeFrames=0,probeCanvas=new OffscreenCanvas(1080,1920),g=probeCanvas.getContext('2d');
 await decodeShot(1812.95,12,1,(f)=>{if(probeFrames++===0){g.fillStyle='#000';g.fillRect(0,0,1080,1920);g.drawImage(f,420,0,1080,1080,0,420,1080,1080)}});
 if(probeFrames!==12)throw Error('decoder probe failed');
 let encoded=0,desc=0,err=null;const enc=new VideoEncoder({output:(c,m)=>{encoded++;if(m.decoderConfig?.description)desc=m.decoderConfig.description.byteLength},error:e=>err=String(e)});
 try{enc.configure({...CFG,hardwareAcceleration:'prefer-hardware'});for(let i=0;i<3;i++){let f=new VideoFrame(probeCanvas,{timestamp:Math.round(i*1e6/60)});enc.encode(f,{keyFrame:i===0});f.close()}await enc.flush();if(err||encoded!==3||!desc)throw Error(err||'encoder probe failed')}finally{if(enc.state!=='closed')enc.close()}
 const ac=new OfflineAudioContext(2,1,48000),audio=await ac.decodeAudioData(await music.arrayBuffer()); if(audio.duration<56.65||!MediaRecorder.isTypeSupported('audio/mp4;codecs=mp4a.40.2'))throw Error('audio capability');const summary=validatePlan(p,s);document.querySelector('#plan').value=JSON.stringify(p,null,2);
 window.__restoreSetup={state:'ready',source:a,summary,encoderProbe:encoded,decoderProbe:probeFrames,audioDuration:audio.duration};document.querySelector('#status').textContent=JSON.stringify(window.__restoreSetup,null,2);
 let b=document.createElement('button');b.id='recovery-render-button';b.textContent='Render verified 26-shot edit (silent)';document.querySelector('#go').after(b);b.onclick=async()=>{b.disabled=true;try{window.__restoreSetup.state='capturing AAC without speakers';await captureSong(music);window.__restoreSetup.state='rendering';(0,eval)(seq)}catch(e){window.__restoreSetup.state='fail';window.__restoreSetup.error=String(e);b.disabled=false}};
}catch(e){window.__restoreSetup={state:'fail',error:String(e)}}})();return 'preflight started';
})()
