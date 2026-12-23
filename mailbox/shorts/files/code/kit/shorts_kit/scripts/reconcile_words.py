"""Strict script/transcript reconciliation using observed word intervals only."""
import functools,json,re,math
from pathlib import Path

ONES="zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split()
TENS="zero ten twenty thirty forty fifty sixty seventy eighty ninety".split()
def spell(n):
    if n<20:return ONES[n]
    if n<100:return TENS[n//10]+(" "+ONES[n%10] if n%10 else "")
    if n<1000:return ONES[n//100]+" hundred"+(" "+spell(n%100) if n%100 else "")
    if n<1000000:return spell(n//1000)+" thousand"+(" "+spell(n%1000) if n%1000 else "")
    return str(n)
def norm(s):return re.sub(r"[^a-z0-9]","",s.casefold())
def word_forms(s):
    raw=s.casefold().strip(" \t.,;:!?")
    compact=norm(raw)
    out={compact}
    m=re.fullmatch(r"[\d,]+",raw)
    if m:
        n=int(raw.replace(",",""))
        out.add(norm(spell(n)))
        if 1100<=n<=2099:
            hi,lo=n//100,n%100
            out.add(norm(spell(hi)+" hundred"+(" "+spell(lo) if lo else "")))
            if lo==0:out.add(norm(spell(hi)+" hundred"))
            elif lo<10:out.update({norm(spell(hi)+" oh "+spell(lo)),norm(spell(hi)+" o "+spell(lo))})   # year style: nineteen oh one
            else:out.add(norm(spell(hi)+" "+spell(lo)))                                                # nineteen twenty four
    # A transcribed numeric range is one measured interval, not invented sub-word timings.
    m=re.fullmatch(r"([\d,]+)[–—-]([\d,]+)",raw)
    if m:
        a,b=(int(m.group(i).replace(",","")) for i in (1,2))
        def variants(n):
            v=[spell(n)]
            if 1100<=n<=1999:v.append(spell(n//100)+" hundred"+(" "+spell(n%100) if n%100 else ""))
            return v
        out.update(norm(x+" to "+y) for x in variants(a) for y in variants(b))
    return out

def forms(tokens):
    result={""}
    for token in tokens:result={a+b for a in result for b in word_forms(token)}
    return result

def reconcile_line(text,raw,line):
    expected=text.split()
    n,m=len(expected),len(raw)
    if not n or not m:raise ValueError(f"Missing observed speech for line {line}")
    for w in raw:
        if not (math.isfinite(float(w["start"])) and math.isfinite(float(w["end"])) and w["end"]>=w["start"]):
            raise ValueError(f"Invalid measured word interval in line {line}")
    if any(a["start"]>b["start"] for a,b in zip(raw,raw[1:])):raise ValueError(f"Unordered measured words in line {line}")
    # Precompute only small contiguous group spellings. No approximate substitution is accepted.
    ef={(i,k):forms(expected[i:i+k]) for i in range(n) for k in range(1,min(8,n-i)+1)}
    rf={(j,k):forms([w["word"] for w in raw[j:j+k]]) for j in range(m) for k in range(1,min(4,m-j)+1)}
    @functools.lru_cache(None)
    def solve(i,j):
        if i==n:
            return (sum(2+float(x.get("probability",0)) for x in raw[j:]),tuple(("skip",k,1) for k in range(j,m)))
        if j==m:return None
        candidates=[]
        # Unexpected raw words are retained in the report, never displayed as scripted captions.
        tail=solve(i,j+1)
        if tail is not None:candidates.append((tail[0]+2+float(raw[j].get("probability",0)),(("skip",j,1),)+tail[1]))
        for k in range(1,min(8,n-i)+1):
            for q in range(1,min(4,m-j)+1):
                if not (ef[i,k]&rf[j,q]):continue
                tail=solve(i+k,j+q)
                if tail is None:continue
                cost=.025*(k+q-2)+.002*sum(1-float(w.get("probability",0)) for w in raw[j:j+q])
                candidates.append((tail[0]+cost,(("match",i,k,j,q),)+tail[1]))
        return min(candidates,key=lambda x:x[0]) if candidates else None
    result=solve(0,0)
    if result is None:
        raise ValueError(f"Line {line} cannot be matched to every scripted token using observed intervals: expected={text!r}; observed={' '.join(w['word'] for w in raw)!r}")
    out=[];extras=[];low=[]
    for op in result[1]:
        if op[0]=="skip":
            extras.append(dict(raw[op[1]]));continue
        _,i,k,j,q=op;chunk=raw[j:j+q]
        canonical=" ".join(expected[i:i+k])
        # Preserve a numeric transcription as a single displayed interval where possible.
        display=chunk[0]["word"] if q==1 and k>1 and re.search(r"\d",chunk[0]["word"]) else canonical
        probability=min(float(w.get("probability",0)) for w in chunk)
        item={"word":display,"start":chunk[0]["start"],"end":max(w["end"] for w in chunk),"probability":probability,"line":line,"script_text":canonical,"observed":[w["word"] for w in chunk],"expected_tokens":k}
        out.append(item)
        if probability<.35:low.append({"script_text":canonical,"probability":probability,"start":item["start"],"end":item["end"]})
    assert sum(w["expected_tokens"] for w in out)==n
    return out,extras,low

def reconcile(project,raw):
    clean=[];report={"expected_words":sum(len(l["text"].split()) for l in project["_lines"]),"raw_words":len(raw),"lines":[],"unexpected_words":[],"low_confidence_matches":[],"requires_listener_review":True,"timings_invented":False}
    for l in project["_lines"]:
        words,extras,low=reconcile_line(l["text"],[w for w in raw if w["line"]==l["id"]],l["id"])
        clean.extend(words);report["unexpected_words"].extend(extras)
        report["low_confidence_matches"].extend(dict(x,line=l["id"]) for x in low)
        report["lines"].append({"line":l["id"],"matched_expected_words":sum(w["expected_tokens"] for w in words),"unexpected_raw_words":len(extras)})
    if any(x["start"]>y["start"] for x,y in zip(clean,clean[1:])):raise ValueError("Non-monotonic reconciled words")
    report["caption_intervals"]=len(clean)
    report["matched_expected_words"]=sum(w["expected_tokens"] for w in clean)
    report["all_script_words_matched"]=report["expected_words"]==report["matched_expected_words"]
    report["high_confidence_unexpected"]=[w for w in report["unexpected_words"] if float(w.get("probability",0))>=.65]
    return clean,report
