"""Extract/repack the embedded resource bundle of the Windows controller.
Use python pack_resources.py unpack source.py resources
or  python pack_resources.py repack source.py resources new_source.py.
Never overwrites a file. Does not execute the controller.
"""
import argparse, base64, hashlib, io, pathlib, re, zipfile
P=pathlib.Path
def read(source):
    text=source.read_text(encoding="utf-8")
    data=re.search(r"^DATA_B64='([A-Za-z0-9+/=]+)'$",text,re.M)
    digest=re.search(r"^DATA_SHA='([0-9a-f]{64})'$",text,re.M)
    if not data or not digest: raise ValueError("Missing resource fields")
    raw=base64.b64decode(data.group(1),validate=True)
    if hashlib.sha256(raw).hexdigest()!=digest.group(1): raise ValueError("Embedded bundle SHA mismatch")
    return text,data,digest,raw
def names(raw):
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        result=z.namelist()
        if len(result)!=len(set(result)) or any(P(n).name!=n or n.startswith(".") or "/" in n or "\\" in n for n in result):
            raise ValueError("Unexpected resource path")
        if z.testzip(): raise ValueError("ZIP CRC failure")
        return result
def main():
    a=argparse.ArgumentParser()
    a.add_argument("action",choices=["unpack","repack"])
    a.add_argument("source",type=P);a.add_argument("resources",type=P);a.add_argument("output",type=P,nargs="?")
    args=a.parse_args();text,data,digest,raw=read(args.source);members=names(raw)
    if args.action=="unpack":
        args.resources.mkdir(parents=True,exist_ok=True)
        with zipfile.ZipFile(io.BytesIO(raw)) as z:
            for n in members:
                with (args.resources/n).open("xb") as f: f.write(z.read(n))
        print("Unpacked",len(members),"verified resources")
    else:
        if args.output is None: raise ValueError("Choose a NEW output path")
        if {p.name for p in args.resources.iterdir() if p.is_file()}!=set(members): raise ValueError("Resource names differ from original manifest")
        buf=io.BytesIO()
        with zipfile.ZipFile(buf,"w",compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
            for n in members:
                p=args.resources/n
                if p.is_symlink(): raise ValueError("Symlinks forbidden")
                info=zipfile.ZipInfo(n,(2026,12,26,0,0,0));info.compress_type=zipfile.ZIP_DEFLATED
                z.writestr(info,p.read_bytes())
        raw=buf.getvalue();names(raw)
        b64=base64.b64encode(raw).decode("ascii");sha=hashlib.sha256(raw).hexdigest()
        text=text[:data.start(1)]+b64+text[data.end(1):]
        text=re.sub(r"^DATA_SHA='[0-9a-f]{64}'$","DATA_SHA='"+sha+"'",text,count=1,flags=re.M)
        compile(text,str(args.output),"exec")
        with args.output.open("x",encoding="utf-8",newline="\n") as f:f.write(text)
        print("Packed",len(members),"resources; SHA256",sha)
if __name__=="__main__": main()
