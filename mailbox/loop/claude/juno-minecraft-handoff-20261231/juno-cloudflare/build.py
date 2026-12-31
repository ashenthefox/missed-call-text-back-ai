from pathlib import Path
import json
p=Path(__file__).parent
s=(p/'index.html').read_text()
s=s.replace(' src="/proof.jpg"','')
s=s.replace('If the cloud session stops, the last genuine frame is retained and the page says offline.','The Java runtime runs separately. This Cloudflare page does not simulate a game when the host is unavailable.')
s=s.replace('Waiting for live Minecraft · showing genuine captured frame','Waiting for the real Minecraft host')
s=s.replace('Runtime offline — last genuine frame','Runtime offline — reconnecting')
s=s.replace('Connecting to the real game…','Connecting to the real game…')
s=s.replace("const $=id=>", """let access='';try{access=decodeURIComponent(location.hash.slice(1))||sessionStorage.getItem('juno-access')||'';if(access){sessionStorage.setItem('juno-access',access);history.replaceState(null,'',location.pathname)}}catch{};if(!access){access=prompt('Enter your Juno playtest access code')||'';try{sessionStorage.setItem('juno-access',access)}catch{}}const auth=()=>({'Authorization':'Bearer '+access});
const $=id=>""")
s=s.replace("headers:{'Content-Type':'application/json'}","headers:{...auth(),'Content-Type':'application/json'}")
s=s.replace("fetch('/api/frame',{cache:'no-store'})","fetch('/api/frame',{cache:'no-store',headers:auth()})")
s=s.replace("if(!r.ok)throw Error(r.status);let h=", "if(r.status===401){$('warning').textContent='Access code invalid — reload with your private playtest link';throw Error('access denied')}if(!r.ok)throw Error(r.status);let h=")
s=s.replace("setTimeout(poll,online?250:1200)","setTimeout(poll,document.hidden?15000:online?400:2500)")
s=s.replace("setInterval(send,200)","setInterval(send,400)")
s=s.replace("if(sending||!online)return","if(sending||!online||document.hidden)return")
(p/'worker.mjs').write_text('const HTML='+json.dumps(s)+';\n'+(p/'relay.mjs').read_text())
