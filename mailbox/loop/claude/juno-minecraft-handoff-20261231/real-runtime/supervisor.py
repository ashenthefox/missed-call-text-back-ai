"""Restart the actual Juno client on transient failure; requires a running host."""
import fcntl, os, pathlib, signal, subprocess, sys, time
root = pathlib.Path(__file__).resolve().parent
lock = open(root / 'supervisor.lock','w')
try: fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
except BlockingIOError: sys.exit('Juno runtime already supervised')
token=sys.stdin.readline().strip()
if not token: sys.exit('Missing site credential')
stop=root/'stop.flag'
stop.unlink(missing_ok=True)
child=None
stopping=False
def halt(*_):
 global stopping
 stopping=True
 stop.touch()
 if child is not None and child.poll() is None: child.terminate()
signal.signal(signal.SIGTERM, halt)
signal.signal(signal.SIGINT, halt)
delay=2
while not stopping and not stop.exists():
 start=time.monotonic()
 child=subprocess.Popen([sys.executable,'-u',str(root/'live_bridge.py')],stdin=subprocess.PIPE)
 try:
  child.stdin.write((token+'\n').encode());child.stdin.close()
 except BrokenPipeError: pass
 code=child.wait()
 if stopping or stop.exists(): break
 if time.monotonic()-start>120: delay=2
 print(f'Juno bridge stopped ({code}); restarting in {delay}s',flush=True)
 until=time.monotonic()+delay
 while not stopping and not stop.exists() and time.monotonic()<until:time.sleep(.25)
 delay=min(delay*2,60)
