/* Actual exported file decode, 1200 frame PTS, central-pixel duplicate/black checks, offline AAC and visual grid. */
(() => {
 let R=window.__sequenceRender;if(R.active||R.errors.length||!R.blob)throw Error('no completed bytes');
 let Q=window.__finalQA={state:'parse',frames:0,black:[],duplicates:[],errors:[],samplePages:0};
 const sleep=ms=>new Promise(ok=>setTimeout(ok,ms));
 (async()=>{try{
 let code=parseSource.toString().replace(/if\(!f\|\|f\.name!==SOURCE_NAME\|\|f\.size!==SOURCE_BYTES\)throw Error\([^;]+;/,'if(!f||f.size!==window.__sequenceRender.blob.size)throw Error("output identity mismatch");').replace('width!==1920||height!==1080','width!==1080||height!==1920').replace('hardwareAcceleration:"prefer-software"','hardwareAcceleration:"prefer-hardware"').replace('window.__nullMP4={f,samples:', 'window.__outputMP4={f,samples:');
 if(code.includes('SOURCE_NAME')||!code.includes('window.__outputMP4='))throw Error('output parser adaptation mismatch');
 const parse=Function('return ('+code+')')(),f=new File([R.blob],'SPOKE-SERVER-CHAOS-01JAN.mp4',{type:'video/mp4'});Q.metadata=await parse(f);
 const s=window.__outputMP4.samples;if(s.N!==1200||s.maxPos!==1199)throw Error('output sample count mismatch');
 let pages=[];for(let i=0;i<4;i++){let c=document.createElement('canvas');c.id='final-review-'+i;c.width=900;c.height=6*340;let g=c.getContext('2d');g.fillStyle='#111';g.fillRect(0,0,c.width,c.height);document.body.append(c);pages.push({c,g})}
 let thumb=new OffscreenCanvas(96,96),g=thumb.getContext('2d',{willReadFrequently:true}),last=null,dupRun=0,maxDup=0,err=null;
 Q.state='decoding actual exported MP4';
 const dec=new VideoDecoder({output:fr=>{try{const i=Q.frames,expect=Math.round(i*1e6/60);if(fr.timestamp!==expect)throw Error('PTS mismatch '+i+' '+fr.timestamp);
  g.drawImage(fr,0,420,1080,1080,0,0,96,96);let d=g.getImageData(0,0,96,96).data,sum=0,max=0,h=2166136261;
  for(let j=0;j<d.length;j+=4){let y=Math.round(.2126*d[j]+.7152*d[j+1]+.0722*d[j+2]);sum+=y;max=Math.max(max,y);h=Math.imul(h^y,16777619)}
  if(sum/(96*96)<4&&max<16)Q.black.push(i);
  if(h===last){Q.duplicates.push(i);dupRun++;maxDup=Math.max(maxDup,dupRun)}else dupRun=0;last=h;
  if(i%10===0){const n=i/10,page=pages[Math.floor(n/30)],k=n%30,x=k%5*180,y=Math.floor(k/5)*340;page.g.drawImage(fr,0,0,1080,1920,x,y,180,320);page.g.fillStyle='#fff';page.g.font='12px Arial';page.g.fillText('f'+i+' '+(i/60).toFixed(2)+'s',x+4,y+334)}
  Q.frames++;Q.maxDuplicateRun=maxDup;Q.pixelCheck='downscaled 96x96 center, black bars excluded';
 }catch(e){err=String(e)}finally{fr.close()}},error:e=>err=String(e)});
 try{dec.configure(s.cfg);let raw=new Uint8Array(await f.arrayBuffer());for(let i=0;i<s.N;i++){if(err)throw Error(err);let a=s.offsets[i];dec.decode(new EncodedVideoChunk({type:s.keys[i]?'key':'delta',timestamp:Math.round((s.pts[i]-s.mediaStart)*1e6/s.scale),duration:Math.round(s.dt[i]*1e6/s.scale),data:raw.subarray(a,a+s.sizes[i])}));if(dec.decodeQueueSize>12){let end=performance.now()+30000;while(dec.decodeQueueSize>=6&&!err){if(performance.now()>end)throw Error('output decode backpressure timeout');await sleep(10)}}}
 await Promise.race([dec.flush(),sleep(60000).then(()=>{throw Error('output decode flush timeout')})]);if(err||Q.frames!==1200)throw Error(err||'decoded '+Q.frames);
 }finally{if(dec.state!=='closed')dec.close()}
 Q.samplePages=4;Q.state='offline audio check';
 let ac=new OfflineAudioContext(2,1,48000),a=await ac.decodeAudioData(await f.arrayBuffer());let sum=0,peak=0,n=0,nonzero=0;for(let ch=0;ch<a.numberOfChannels;ch++){const z=a.getChannelData(ch);for(let j=0;j<z.length;j++){let v=z[j];sum+=v*v;peak=Math.max(peak,Math.abs(v));if(Math.abs(v)>1e-5)nonzero++;n++}}
 Q.audio={actualDecoded:true,duration:a.duration,channels:a.numberOfChannels,sampleRate:a.sampleRate,rmsDb:20*Math.log10(Math.sqrt(sum/n)),peakDb:20*Math.log10(peak),nonzeroRatio:nonzero/n};
 Q.state='complete';Q.technicalPass=Q.frames===1200&&Q.black.length===0&&Q.maxDuplicateRun<6&&Math.abs(a.duration-20)<.15&&nonzero/n>.5;
 }catch(e){Q.state='fail';Q.errors.push(String(e))}})();return {started:true,sha:R.sha,size:R.blob.size}
})()
