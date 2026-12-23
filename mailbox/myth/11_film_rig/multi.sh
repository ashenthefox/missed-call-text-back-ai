# multi.sh out.jpg step cols clip...
o=$1; st=$2; c=$3; shift 3; i=0; for k in "$@"; do bash sheet.sh $k raw/_$i.jpg $st $c 8; i=$((i+1)); done
python3 - "$o" $i <<'P'
import sys
from PIL import Image
I=[]
for k in range(int(sys.argv[2])):
    p=f'/home/claude/film/raw/_{k}.jpg'; i=Image.open(p).convert('RGB'); b=i.convert('L').point(lambda v:255 if v>14 else 0).getbbox(); I.append(i.crop(b))
W=max(i.width for i in I); o=Image.new('RGB',(W,sum(i.height+6 for i in I)),(255,0,0)); y=0
for i in I: o.paste(i,(0,y)); y+=i.height+6
o.thumbnail((2000,2000)); o.save(sys.argv[1],quality=78); print(o.size)
P
