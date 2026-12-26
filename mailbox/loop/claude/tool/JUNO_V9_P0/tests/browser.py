import os,sys,types,tempfile,shutil,importlib.util,pathlib,json,threading,time,subprocess
from playwright.sync_api import sync_playwright, expect
tool=pathlib.Path(sys.argv[1]).resolve().parent
exec((tool/'boot_common.py').read_text())
url=[];j.open_chrome=url.append;j.half_affinity=lambda:{};j.no_click_freeze=lambda:None;j.keep_awake=lambda x:None;j.mem_status=lambda:{};j.detect_devices=lambda:{'cycles':'CPU'}
j.log=lambda x:None
orig=j.run
def fixture(a,*args,**kw):
    if 'readiness' in a:return subprocess.CompletedProcess(a,0,'READINESS PREFLIGHT: PASS')
    return orig(a,*args,**kw)
j.run=fixture
j.proof_key=lambda *a:'sim'
j.evidence=lambda key:None
threading.Thread(target=j.serve,daemon=True).start()
for _ in range(200):
    if url:break
    time.sleep(.02)
with sync_playwright() as pl:
    browser=pl.chromium.launch(executable_path=os.environ.get('TEST_CHROME'),headless=True,args=['--no-sandbox'])
    page=browser.new_page(viewport={'width':1280,'height':860})
    error=[];page.on('pageerror',lambda e:error.append(str(e)))
    page.goto(url[0]);expect(page.locator('#badge')).to_have_text('CHECK BLOCKED LANES',timeout=10000)
    desc=page.locator('#queue').inner_text()
    assert all(s in desc for s in ['edit  READY','minecraft  READY','ashen  BLOCKED','shoebilly  BLOCKED']),desc
    print('PASS per-lane status actually visible in Chromium with missing simulated evidence')
    j.evidence=lambda key:{'fingerprint':key}
    page.locator('#recheck').click()
    expect(page.locator('#badge')).to_contain_text('READY',timeout=12000)
    assert page.locator('#queue').inner_text().count('  READY')==4
    print('PASS recheck changed all four simulated lanes to ready')
    page.locator('#command').fill('bad-command')
    page.locator('#submit').click()
    expect(page.locator('#commandError')).not_to_be_empty()
    assert not error,error
    print('PASS refused invalid command, no page errors')
    browser.close()
shutil.rmtree(T)
