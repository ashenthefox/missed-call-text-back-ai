import importlib.util,sys,subprocess,types
sp=importlib.util.spec_from_file_location('j',sys.argv[1]);j=importlib.util.module_from_spec(sp);sp.loader.exec_module(j)
G=1<<30;R=lambda o,c:subprocess.CompletedProcess([],c,o)
low=R('OK ffmpeg\nMISSING 20 GiB free where the work goes (C:/x): 19\nREADINESS PREFLIGHT: FAIL\n',1)
two=R(low.stdout+'MISSING venv interpreter\n',1);good=R('READINESS PREFLIGHT: PASS\n',0);crash=R('Traceback\n',1)
bad=0
def ok(c,w):
    global bad;bad+=not c;print('PASS' if c else 'FAIL',w)
for lane in ('ashen','shoebilly'):
    ok(j.assess(lane,low,{},19*G)['ready'],lane+' ready with 19 GiB free')
    ok(not j.assess(lane,low,{},5*G)['ready'],lane+' blocked with 5 GiB')
    ok(not j.assess(lane,two,{},19*G)['ready'],lane+' still blocked by another missing item')
    ok(not j.assess(lane,crash,{},19*G)['ready'],lane+' crash stays blocked')
    ok(j.assess(lane,good,{},19*G)['ready'],lane+' normal pass')
ok(not j.assess('edit',low,{},19*G)['ready'],'other lanes unchanged')
j.W=j.ROOT=types.SimpleNamespace(exists=lambda:True);j.mem_status=lambda:{}
j.shutil=types.SimpleNamespace(disk_usage=lambda p:types.SimpleNamespace(free=19*G))
try:j.check_storage('shoebilly');ok(True,'storage check passes at 19 GiB')
except Exception as e:ok(False,str(e))
j.LAST_SETUP['readiness']={'ashen':{'ready':True,'reasons':[]}};ok(j.current_lanes()['ashen']['ready'],'lane stays ready at 19 GiB')
print('FAILURES',bad);sys.exit(bool(bad))
