import { DurableObject } from "cloudflare:workers";
const HEAD={'Cache-Control':'no-store','X-Content-Type-Options':'nosniff','Referrer-Policy':'no-referrer','X-Frame-Options':'DENY'};
const ok=(body,status=200)=>Response.json(body,{status,headers:HEAD});
const allowed=new Set(['up','down','left','right','jump','sprint','sneak','use','attack']);
const finite=(v,min,max)=>Math.max(min,Math.min(max,Number.isFinite(Number(v))?Number(v):0));
const commandNames=new Set(['camera','inventory','close','hud','slot','click','tap']);
function sanitize(x){
 return {client:String(x.client||'').slice(0,80),seq:finite(x.seq,0,1e12),keys:Array.isArray(x.keys)?x.keys.filter(k=>allowed.has(k)).slice(0,9):[],dx:finite(x.dx,-1e7,1e7),dy:finite(x.dy,-1e7,1e7),commands:Array.isArray(x.commands)?x.commands.slice(0,24).filter(c=>c&&commandNames.has(c.name)&&Number.isSafeInteger(c.id)):[],at:Date.now()};
}
async function matches(a,b){
 if(!a||!b||a.length>300)return false;
 const e=new TextEncoder();const [x,y]=await Promise.all([crypto.subtle.digest('SHA-256',e.encode(a)),crypto.subtle.digest('SHA-256',e.encode(b))]);
 let v=0;const aa=new Uint8Array(x),bb=new Uint8Array(y);for(let i=0;i<aa.length;i++)v|=aa[i]^bb[i];return v===0;
}
export class Relay extends DurableObject{
 constructor(ctx,env){super(ctx,env);this.frame=null;this.meta=null;this.input=null;this.lastViewer=0;}
 // Frames and controls are transient by design. The actual world persists on its host.
 async push(bytes,meta){
  this.frame=bytes;this.meta={...meta,sent:Date.now()};return {input:this.input&&Date.now()-this.input.at<12000?this.input:null,viewer:Date.now()-this.lastViewer<15000};
 }
 async view(){this.lastViewer=Date.now();return {frame:this.frame,meta:this.meta};}
 async control(input){this.lastViewer=Date.now();this.input=input;return {accepted:input.seq};}
}
export default {async fetch(req,env){
 const url=new URL(req.url),p=url.pathname,m=req.method;
 if(p==='/'&&m==='GET')return new Response(HTML,{headers:{...HEAD,'Content-Type':'text/html; charset=utf-8','Content-Security-Policy':"default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; img-src blob: data:; connect-src 'self'; base-uri 'none'; form-action 'none'; frame-ancestors 'none'"}});
 if(p==='/health'&&m==='GET')return ok({service:'juno-relay',runtime:'external-java-host-required'});
 const game=env.GAME.getByName('juno-main');
 const auth=req.headers.get('Authorization')||'';
 if(p==='/api/frame'&&m==='POST'){
  if(!await matches(auth,'Bearer '+env.HOST_TOKEN))return ok({error:'Unauthorized'},401);
  if(Number(req.headers.get('content-length')||0)>400000)return ok({error:'frame too large'},413);
  let meta;try{meta=JSON.parse(req.headers.get('X-Juno-State')||'{}');if(!meta||typeof meta!=='object'||Array.isArray(meta)||JSON.stringify(meta).length>12000)throw Error();}catch{return ok({error:'invalid state'},400)}
  const bytes=await req.arrayBuffer();const b=new Uint8Array(bytes);
  if(b.length<4||b.length>400000||b[0]!==255||b[1]!==216||b[b.length-2]!==255||b[b.length-1]!==217)return ok({error:'invalid jpeg'},400);
  return ok(await game.push(bytes,meta));
 }
 if((p==='/api/frame'&&m==='GET')||(p==='/api/input'&&m==='POST')){
  if(!await matches(auth,'Bearer '+env.PLAY_TOKEN))return ok({error:'Unauthorized'},401);
  if(p==='/api/frame'){
   const f=await game.view();if(!f.frame||!f.meta)return ok({error:'Minecraft host offline'},503);
   return new Response(f.frame,{headers:{...HEAD,'Content-Type':'image/jpeg','X-Juno-State':JSON.stringify(f.meta)}});
  }
  if(Number(req.headers.get('content-length')||0)>16384)return ok({error:'input too large'},413);
  const raw=await req.text();if(raw.length>16384)return ok({error:'input too large'},413);
  let x;try{x=JSON.parse(raw);if(!x||typeof x!=='object'||Array.isArray(x))throw Error();}catch{return ok({error:'invalid input'},400)}
  return ok(await game.control(sanitize(x)));
 }
 return ok({error:'not found'},404);
}};
