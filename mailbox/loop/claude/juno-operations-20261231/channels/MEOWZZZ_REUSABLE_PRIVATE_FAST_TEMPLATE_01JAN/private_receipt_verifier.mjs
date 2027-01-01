export function verifyPrivateReceipt(c,r){
 const must=(x,m)=>{if(!x)throw Error(m)};
 must(r&&r.status==="PRIVATE_FAST_MASTER_DISK_HASH_VERIFIED_NOT_NATIVE_E7"&&r.nativeE7===false&&r.publicationByWorker===false,"scope must stay private/non-E7");
 must(r.sourcePredecode?.length===c.plan.length&&r.sourcePredecode.every((x,i)=>x.i===i&&x.delivered===c.plan[i].frames),"exact source predecode");
 must(r.sourceVisualReview?.length===c.plan.length&&r.sourceVisualReview.every((x,i)=>x.i===i&&x.reviewed===true&&typeof x.note==="string"&&x.note.length>=8),"actual source visual review required");
 must(r.finalVisualReview?.length===c.plan.length&&r.finalVisualReview.every((x,i)=>x.i===i&&x.reviewed===true&&typeof x.note==="string"&&x.note.length>=8),"actual final visual review required");
 must(r.audioSha256===c.audioSha256,"local measured audio identity");
 const d=r.disk,q=d?.qa;
 must(d?.matches===true&&d.name===c.outputName&&d.bytes===q?.bytes&&/^[a-f0-9]{64}$/.test(d.sha)&&d.sha===q.sha,"exact disk vs final output");
 must(q.frames===1200&&q.video?.frameCount===1200&&q.video.width===1080&&q.video.height===1920&&q.video.seconds===20&&q.video.keyframes===c.plan.length&&q.black===0&&q.exactGridDuplicate===0&&q.nearFreezeFrames===0&&q.error===null,"actual independent video QA");
 must(q.audio?.channels===2&&q.audio?.sampleRate===48000&&q.audio.decodedSamples>=950000&&q.audio.decodedSamples<=970000,"actual local AAC QA");
 must(q.cutFramesObserved.length===c.plan.length&&q.cutFramesObserved.every((x,i)=>x===c.plan[i].outFrame),"actual encoded cutting");
 must(d.renderShots.length===c.plan.length&&d.renderShots.every((x,i)=>{let a=c.plan[i];return x.i===i&&x.outFrame===a.outFrame&&x.firstSourceFrame===Math.round(a.source*60)&&x.lastDisplay===x.firstSourceFrame+a.frames-1&&x.frames===a.frames&&x.decoded===a.frames;}),"source frame and output continuity");
 return {status:"PRIVATE_FAST_RECEIPT_STRUCTURAL_PASS",nativeE7:false,publishAuthorized:false,frames:1200,sha256:d.sha};
}
