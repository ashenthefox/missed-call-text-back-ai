"""Isolated fail-closed selection contract. No protected file IO or engine side effects."""
from dataclasses import dataclass, replace
from decimal import Decimal, ROUND_FLOOR, ROUND_CEILING
from collections import Counter
import re, json, hashlib

MAX_USES=2
MAX_TOTAL_OVERLAP_US=100_000
MAX_PAIR_OVERLAP_US=50_000
SHA=re.compile(r"^[0-9a-f]{64}$")
KEY=re.compile(r"^[0-9a-f]{8}$")
def is_sha(x):
    return isinstance(x,str) and SHA.fullmatch(x) is not None
def as_us(value, rounding):
    d=Decimal(str(value))
    if not d.is_finite(): raise ValueError("nonfinite time")
    return int((d*1_000_000).to_integral_value(rounding=rounding))
@dataclass(frozen=True)
class Take:
    slot:int
    source_sha:str
    moment:str
    start_us:int
    end_us:int
    phase:str
    native_key:str|None=None
    render_sha:str|None=None
    plan_sha:str|None=None
    def __post_init__(self):
        if not isinstance(self.slot,int) or self.slot<0 or not is_sha(self.source_sha): raise ValueError("invalid slot/source identity")
        if not isinstance(self.moment,str) or not self.moment or self.phase not in ("A","B","C"): raise ValueError("invalid moment or phase")
        if not isinstance(self.start_us,int) or not isinstance(self.end_us,int) or self.start_us<0 or self.end_us<=self.start_us: raise ValueError("invalid source span")
        if self.native_key is not None and not KEY.fullmatch(self.native_key): raise ValueError("invalid native key")
        if self.render_sha is not None and not is_sha(self.render_sha): raise ValueError("invalid full render fingerprint")
        if self.plan_sha is not None and not is_sha(self.plan_sha): raise ValueError("invalid plan fingerprint")
def from_plan_row(slot, source_sha, shot, native_key=None, render_sha=None, plan_sha=None):
    start=Decimal(str(shot["ss"])); length=(Decimal(str(shot["t1"]))-Decimal(str(shot["t0"])))*Decimal(str(shot["speed"]))
    if not start.is_finite() or not length.is_finite() or length<=0: raise ValueError("invalid native source time")
    return Take(slot,source_sha,shot["moment"],as_us(start,ROUND_FLOOR),as_us(start+length,ROUND_CEILING),shot["phase"],native_key,render_sha,plan_sha)
def overlap(a,b):
    return max(0,min(a.end_us,b.end_us)-max(a.start_us,b.start_us)) if a.source_sha==b.source_sha else 0
@dataclass(frozen=True)
class Visual:
    take:Take
    decision:str
    code_verified:bool
    named_hero:bool=False
    fight_id:str|None=None
    raw_source_defect:bool=False
    reason:str=""
    def __post_init__(self):
        if self.decision not in ("APPROVED","REJECTED"): raise ValueError("invalid review decision")
        if self.named_hero and self.decision!="APPROVED": raise ValueError("rejected shot cannot credit hero")
        if self.raw_source_defect and self.decision!="REJECTED": raise ValueError("raw defect must be explicitly rejected")
        if self.fight_id is not None and (not isinstance(self.fight_id,str) or not self.fight_id.strip()): raise ValueError("invalid fight identity")
def render_fingerprint(source_sha, engine_sha, config_sha, context_sha, shot):
    """Hash complete actual render-affecting shot plus immutable context.
    context_sha must be produced by the integration from exact relevant neighboring
    transitions, global visual settings and timeline context, not a fabricated token.
    No legacy 8-character key is promoted into this identity."""
    if not all(is_sha(x) for x in (source_sha,engine_sha,config_sha,context_sha)):
        raise ValueError("missing actual source/engine/config/render-context identity")
    required={"ss","t0","t1","speed","focus","box","mode","hue","trans","zoom","rot","shake","bloom"}
    if not isinstance(shot,dict) or not required.issubset(shot):
        raise ValueError("incomplete actual render-affecting shot fields")
    data={"schema":"juno-render-fingerprint-proposal-v1","source_sha":source_sha,
          "engine_sha":engine_sha,"config_sha":config_sha,"context_sha":context_sha,
          "shot":shot}
    return hashlib.sha256(json.dumps(data,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode("utf-8")).hexdigest()
def exact_render(a,b):
    return bool(a.render_sha and b.render_sha and a.render_sha==b.render_sha and a.source_sha==b.source_sha and a.start_us==b.start_us and a.end_us==b.end_us and a.moment==b.moment and a.phase==b.phase and a.native_key is not None and a.native_key==b.native_key)
def same_legacy_slot(a,b):
    # Legacy native 8-hex keys are not full render fingerprints. Lock only the
    # exact same immutable plan snapshot and slot, never reuse as new approval.
    return bool(a.plan_sha and b.plan_sha and a.plan_sha==b.plan_sha and a.slot==b.slot and a.native_key and a.native_key==b.native_key and a.source_sha==b.source_sha and a.moment==b.moment and a.start_us==b.start_us and a.end_us==b.end_us and a.phase==b.phase)
def visual_disposition(take, history, *, preserve_existing=False):
    h=tuple(history)
    rejected=[v for v in h if v.decision=="REJECTED" and v.code_verified]
    # An unresolved same-key rejection or physically confirmed raw source defect
    # may never be overruled by numeric planning or a different source alias.
    if any(v.take.source_sha==take.source_sha and v.take.native_key is not None and v.take.native_key==take.native_key for v in rejected):
        return "HOLD_REJECTED_NATIVE_KEY"
    if any(v.raw_source_defect and overlap(v.take,take)>0 for v in rejected):
        return "HOLD_RAW_SOURCE_DEFECT"
    approved=[v for v in h if v.decision=="APPROVED" and v.code_verified]
    if any(exact_render(v.take,take) for v in approved):
        return "EXACT_RENDER_APPROVED"
    if preserve_existing and any(same_legacy_slot(v.take,take) for v in approved):
        return "LOCK_EXISTING_LEGACY_SLOT_ONLY"
    if any(overlap(v.take,take)>0 for v in rejected):
        return "HOLD_REJECTED_SPAN_NEEDS_FRESH_ACTUAL_REVIEW"
    if any(v.take.source_sha==take.source_sha and v.take.native_key and v.take.native_key==take.native_key for v in approved):
        return "HOLD_APPROVAL_IDENTITY_NOT_FULLY_VERIFIED"
    return "CANDIDATE_UNREVIEWED"
@dataclass(frozen=True)
class Ledger:
    takes:tuple[Take,...]=()
    def __post_init__(self):
        if not isinstance(self.takes,tuple): raise ValueError('ledger must use immutable tuple')
        if len({x.slot for x in self.takes})!=len(self.takes) or max(self.counts.values(),default=0)>MAX_USES: raise ValueError('invalid initial reservations')
        if any(abs(x.slot-y.slot)==1 and x.moment==y.moment or overlap(x,y)>MAX_PAIR_OVERLAP_US for i,x in enumerate(self.takes) for y in self.takes[:i]): raise ValueError('invalid initial adjacency/overlap')
        if self.total_overlap>MAX_TOTAL_OVERLAP_US: raise ValueError('invalid initial total overlap')
    @property
    def counts(self):
        return Counter(x.moment for x in self.takes)
    @property
    def total_overlap(self):
        return sum(overlap(x,y) for i,x in enumerate(self.takes) for y in self.takes[:i])
    def try_reserve(self,take):
        # One immutable ledger for build, reserved drop, reserved end, chorus,
        # repair slots. No reset, no unlogged direct increment, no fallback.
        if any(x.slot==take.slot for x in self.takes): return None,"HOLD_SLOT_ALREADY_RESERVED"
        if self.counts[take.moment]>=MAX_USES: return None,"HOLD_MAX_USES"
        if any(abs(x.slot-take.slot)==1 and x.moment==take.moment for x in self.takes): return None,"HOLD_ADJACENT_REPEAT"
        pairs=[overlap(x,take) for x in self.takes]
        if any(p>MAX_PAIR_OVERLAP_US for p in pairs): return None,"HOLD_SOURCE_PAIR_OVERLAP"
        if self.total_overlap+sum(pairs)>MAX_TOTAL_OVERLAP_US: return None,"HOLD_TOTAL_OVERLAP"
        return Ledger(self.takes+(take,)),"RESERVED"
@dataclass(frozen=True)
class ReviewedRange:
    source_sha:str
    moment:str
    start_us:int
    end_us:int
    review_sha:str
    source_review_verified:bool
    def __post_init__(self):
        if not is_sha(self.source_sha) or not is_sha(self.review_sha) or self.start_us<0 or self.end_us<=self.start_us: raise ValueError("invalid reviewed source range")
    def covers(self,take):
        return self.source_review_verified and self.source_sha==take.source_sha and self.moment==take.moment and self.start_us<=take.start_us and take.end_us<=self.end_us
def choose_candidate(ledger, ordered_candidates, history, reviewed_ranges, *, preserve_existing=False):
    # Existing upstream ordering, quality scores, role filters and timing remain
    # untouched. This only constrains eligible candidates; no substitute fallback.
    reasons=[]
    for take in ordered_candidates:
        if not any(r.covers(take) for r in reviewed_ranges):
            reasons.append((take.moment,"HOLD_UNVERIFIED_SOURCE_RANGE"));continue
        status=visual_disposition(take,history,preserve_existing=preserve_existing)
        if status.startswith("HOLD"):
            reasons.append((take.moment,status));continue
        updated,reason=ledger.try_reserve(take)
        if updated is not None:
            return updated,take,status,reasons
        reasons.append((take.moment,reason))
    return ledger,None,"HOLD_NO_ELIGIBLE_CANDIDATE",reasons
def numeric_repeat_audit(takes):
    ts=tuple(takes); counts=Counter(x.moment for x in ts)
    return {"shots":len(ts),"distinct_moments":len(counts),"max_uses":max(counts.values(),default=0),
            "adjacent_same":sum(a.moment==b.moment for a,b in zip(sorted(ts,key=lambda t:t.slot),sorted(ts,key=lambda t:t.slot)[1:])),
            "overlap_us":sum(overlap(x,y) for i,x in enumerate(ts) for y in ts[:i]),
            "duplicate_slots":len(ts)-len({x.slot for x in ts})}
def repair_inventory(takes,history,plan_sha):
    if not is_sha(plan_sha): raise ValueError("immutable plan snapshot required")
    locked=[]; blocked=[]; unknown=[]
    for t in takes:
        status=visual_disposition(t,history,preserve_existing=t.plan_sha==plan_sha)
        if status in ("LOCK_EXISTING_LEGACY_SLOT_ONLY","EXACT_RENDER_APPROVED"): locked.append(t.slot)
        elif status.startswith("HOLD"): blocked.append((t.slot,status))
        else: unknown.append(t.slot)
    return {"locked_legacy_or_exact":locked,"blocked":blocked,"unverified":unknown,"status":"HOLD_REPAIR_REQUIRED" if blocked or unknown else "REVIEWED_SNAPSHOT_ONLY","native_e7":False}
def visual_readiness_report(takes,history):
    # This is additional evidence accounting, not native certification.
    # Only independent exact rendered shot review and explicit fight IDs count.
    exact=[]
    for t in takes:
        matches=[v for v in history if v.decision=="APPROVED" and v.code_verified and exact_render(v.take,t)]
        if len(matches)==1 and visual_disposition(t,history)=="EXACT_RENDER_APPROVED": exact.append(matches[0])
    ch=[t for t in takes if t.phase=="B"]
    heroes=[v for v in exact if v.named_hero]
    chorus_hero=sum(v.take.phase=="B" for v in heroes)
    distinct=len({(v.take.source_sha,v.take.moment) for v in heroes})
    fights=len({v.fight_id for v in heroes if v.fight_id})
    return {"exact_visual_approved":len(exact),"shots":len(takes),"distinct_named_hero_moments":distinct,
            "verified_fights":fights,"chorus_named_hero":chorus_hero,"chorus_shots":len(ch),
            "all_exact_reviewed":len(exact)==len(takes),"minimum_8_hero_4_fights":distinct>=8 and fights>=4,
            "chorus_70_pct":bool(ch) and chorus_hero*100>=70*len(ch),
            "native_e7":False,"publication_authorized":False}
