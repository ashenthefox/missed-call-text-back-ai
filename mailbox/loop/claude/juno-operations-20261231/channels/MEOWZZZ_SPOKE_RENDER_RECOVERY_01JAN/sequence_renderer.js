/* Owner-local Juno Spoke renderer patch. Inject into original local HTML, not a replacement for E7. */
(() => {
 const p=JSON.parse(document.querySelector('#plan').value),m=window.__nullMP4,s=m.samples;
 validatePlan(p,s); if(!window.__nullAudioIndex||window.__spokeRender?.active||window.__sequenceRender?.active)throw Error('audio or active job');
 let R=window.__sequenceRender={phase:'sequential hardware decode/encode',active:true,frame:0,encoded:0,shots:[],errors:[],audioBytes:window.__nullAudioIndex.u.length};
 let all=[],description=null;
 const clamp=(x,a,b)=>Math.max(a,Math.min(b,x)),clip=x=>clamp(x,0,1),sleep=ms=>new Promise(ok=>setTimeout(ok,ms));
 async function throttle(pred,label,ms=20000){let end=performance.now()+ms;while(!pred()){if(performance.now()>end)throw Error(label+' backpressure timeout');await sleep(10)}}
 async function decodeBuffered(q){
  let first=Math.round(q.source*60),last=first+q.frames-1,lo=s.N,hi=-1;
  for(let k=first;k<=last;k++){let i=s.displayMap[k];lo=Math.min(lo,i);hi=Math.max(hi,i)}
  while(lo>0&&!s.keys[lo])lo--;hi=Math.min(s.N-1,hi+16);
  let buf=[],err=null;const c=new OffscreenCanvas(1080,1080),g=c.getContext('2d',{alpha:false});
  const dec=new VideoDecoder({output:f=>{try{let k=Math.round(f.timestamp*60/1e6);if(k<first||k>last)return;if(k!==first+buf.length)throw Error('PTS gap at '+k);
    let j=buf.length,u=j/Math.max(1,q.frames-1),chorus=q.outFrame+j>=540,wiggle=chorus?Math.sin(j*.34)*Math.exp(-j*.14):0,zoom=1.025+(chorus?.035:.045)*u+(chorus?.03*Math.exp(-j/4):0),sz=1080/zoom,cx=clamp(q.cx*1920+Math.sin(u*Math.PI)*(q.i%2?-12:12),sz/2,1920-sz/2),cy=clamp(q.cy*1080,sz/2,1080-sz/2);
    g.save();g.fillStyle='#000';g.fillRect(0,0,1080,1080);g.translate(540,540);g.rotate((q.i%2?1:-1)*wiggle*.008);g.filter='brightness('+q.bright+') contrast(1.035) saturate(1.045)';g.drawImage(f,cx-sz/2,cy-sz/2,sz,sz,-550,-550,1100,1100);g.restore();
    buf.push(c.transferToImageBitmap());R.buffered=buf.length;
   }catch(e){err=String(e)}finally{f.close()}},error:e=>err=String(e)});
  try{
   dec.configure({...s.cfg,hardwareAcceleration:'prefer-hardware'});
   let a=s.offsets[lo],z=s.offsets[hi]+s.sizes[hi],data=new Uint8Array(await m.f.slice(a,z).arrayBuffer());
   for(let i=lo;i<=hi;i++){if(err)throw Error(err);let off=s.offsets[i]-a;dec.decode(new EncodedVideoChunk({type:s.keys[i]?'key':'delta',timestamp:Math.round((s.pts[i]-s.mediaStart)*1e6/s.scale),duration:Math.round(s.dt[i]*1e6/s.scale),data:data.subarray(off,off+s.sizes[i])}));if(dec.decodeQueueSize>8)await throttle(()=>dec.decodeQueueSize<5||err,'decoder',20000)}
   await Promise.race([dec.flush(),sleep(45000).then(()=>{throw Error('decoder flush timeout')})]);
   if(err||buf.length!==q.frames)throw Error(err||'decoded '+buf.length+'/'+q.frames);
   return {buf,lo,hi,last};
  }catch(e){for(const b of buf)b.close();throw e}finally{if(dec.state!=='closed')dec.close()}
 }
 async function encodeBuffered(q,decoded){
  let err=null,samples=[],desc=null;const c=new OffscreenCanvas(1080,1920),g=c.getContext('2d',{alpha:false});
  const enc=new VideoEncoder({output:(ck,meta)=>{if(meta.decoderConfig?.description)desc=new Uint8Array(meta.decoderConfig.description).slice();let b=new Uint8Array(ck.byteLength);ck.copyTo(b);samples.push({data:b,key:ck.type==='key',ts:ck.timestamp});R.encoded=all.length+samples.length},error:e=>err=String(e)});
  try{enc.configure({...CFG,hardwareAcceleration:'prefer-hardware'});
   for(let j=0;j<decoded.buf.length;j++){if(err)throw Error(err);const idx=q.outFrame+j,t=idx/60;
    g.fillStyle='#000';g.fillRect(0,0,1080,1920);g.drawImage(decoded.buf[j],0,420);decoded.buf[j].close();decoded.buf[j]=null;
    if(t<3.72){let a=t>3.35?clip((3.72-t)/.37):1;g.save();g.globalAlpha=a;g.fillStyle='#f9f9fb';g.fillRect(90,459,900,99);g.font='900 63px Arial';g.fillStyle='#101014';g.textAlign='center';g.textBaseline='middle';g.fillText(HOOK,540,510,850);g.restore()}
    if(idx>=540&&idx<545){g.fillStyle='rgba(255,255,255,'+(.30*(1-(idx-540)/5))+')';g.fillRect(0,420,1080,1080)}
    if(q.i===p.length-1){let w='MEOWZZZ';g.save();g.textBaseline='middle';g.textAlign='center';g.font='italic 900 115px Arial Black, Arial';for(let k=0;k<w.length;k++){let a=clip((j-k*1.5)/6);if(a<=0)continue;let x=540+(k-3)*104,yy=1275-(1-a)*70;g.save();g.translate(x,yy);g.scale(.85+a*.15,1.15-a*.15);g.globalAlpha=a;g.shadowColor='#fa1525';g.shadowBlur=25;g.lineJoin='round';g.strokeStyle='#3b000b';g.lineWidth=13;g.strokeText(w[k],0,0);g.fillStyle='#ff243f';g.fillText(w[k],0,0);g.shadowBlur=0;g.strokeStyle='#ff9b9b';g.lineWidth=1.4;g.strokeText(w[k],0,0);g.restore()}g.restore()}
    let f=new VideoFrame(c,{timestamp:Math.round(idx*1e6/60),duration:Math.round((idx+1)*1e6/60)-Math.round(idx*1e6/60)});enc.encode(f,{keyFrame:j===0});f.close();R.frame=idx+1;if(enc.encodeQueueSize>6)await throttle(()=>enc.encodeQueueSize<3||err,'encoder',20000);
   }
   await Promise.race([enc.flush(),sleep(45000).then(()=>{throw Error('encoder flush timeout')})]);if(err||samples.length!==q.frames||!desc)throw Error(err||'encoded '+samples.length+'/'+q.frames);
   for(let j=0;j<samples.length;j++)if(samples[j].ts!==Math.round((q.outFrame+j)*1e6/60))throw Error('encoded timestamp mismatch');
   if(!description)description=desc;else if(desc.length!==description.length||desc.some((x,i)=>x!==description[i]))throw Error('per-shot AVC config mismatch');all.push(...samples);
  }finally{if(enc.state!=='closed')enc.close();for(let b of decoded.buf)if(b)b.close()}
 }
 (async()=>{try{for(const q of p){R.current=q.label;R.phase='Decode shot '+(q.i+1);R.buffered=0;let d=await decodeBuffered(q);R.phase='Encode shot '+(q.i+1);await encodeBuffered(q,d);R.shots.push({i:q.i,source:q.source,frames:q.frames,decoderStart:d.lo,decoderEnd:d.hi,lastDisplay:d.last});await sleep(20)}
 if(all.length!==1200)throw Error('final frame count '+all.length);R.phase='Muxing';let x=window.__muxNull(all,description);R.blob=x.blob;R.result=x;R.sha=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',await R.blob.arrayBuffer())),b=>b.toString(16).padStart(2,'0')).join('');R.phase='Encoded 1200 frames; full output QA pending';R.active=false;document.querySelector('video').muted=true;document.querySelector('video').src=URL.createObjectURL(R.blob);
 }catch(e){R.active=false;R.phase='FAILED';R.errors.push(String(e))}})();
 return {started:true,shots:p.length,mode:'never simultaneous decoder and encoder; reuse verified AAC'}
})()
