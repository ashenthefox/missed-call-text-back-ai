from pathlib import Path
from e7_selector_contract import *
import json
FIXTURE=json.loads(Path(__file__).with_name('ACTUAL_VISUAL_FIXTURE.json').read_text(encoding='utf-8'))
import unittest, json, hashlib
from dataclasses import replace

def actual(f):
    prov=f["provenance"]
    takes=[from_plan_row(x["slot"],prov["sourceSha"],x,x["key"],None,prov["planSha"]) for x in f["rows"]]
    review=[Visual(t,"APPROVED" if x["ok"] else "REJECTED",x["code_verified"],x["hero"]=="yes",reason="historic source-bound visual decision") for t,x in zip(takes,f["rows"])]
    return takes,review

class NativeSelectorProposalTests(unittest.TestCase):
    def setUp(self):
        self.f=FIXTURE
        self.t,self.v=actual(self.f)
    def mk(self,slot,moment="REAL_TEST_MOMENT",a=0,b=200000,source="a"*64,key=None,sig=None,plan=None,phase="B"):
        return Take(slot,source,moment,a,b,phase,key,sig,plan)
    def coverage(self,*takes):
        return tuple(ReviewedRange(x.source_sha,x.moment,x.start_us,x.end_us,"d"*64,True) for x in takes)
    def test_actual_fixture_31_exact_rows_and_23_good_8_bad(self):
        self.assertEqual(len(self.t),31)
        res=repair_inventory(self.t,self.v,self.f["provenance"]["planSha"])
        self.assertEqual(len(res["locked_legacy_or_exact"]),23)
        self.assertEqual(len(res["blocked"]),8)
        self.assertFalse(res["native_e7"])
        self.assertEqual(res["status"],"HOLD_REPAIR_REQUIRED")
    def test_actual_native_plan_repeat_floor_and_overlap(self):
        a=numeric_repeat_audit(self.t)
        self.assertEqual(a["distinct_moments"],21)
        self.assertEqual(a["max_uses"],2)
        self.assertEqual(a["adjacent_same"],0)
        self.assertLessEqual(a["overlap_us"],100000)
    def test_actual_legacy_approved_does_not_recertify(self):
        x=self.t[0]
        self.assertEqual(visual_disposition(x,self.v),"HOLD_APPROVAL_IDENTITY_NOT_FULLY_VERIFIED")
        self.assertEqual(visual_readiness_report(self.t,self.v)["exact_visual_approved"],0)
    def test_actual_legacy_snapshot_changes_block_reuse(self):
        x=replace(self.t[0],plan_sha="e"*64)
        self.assertEqual(visual_disposition(x,self.v,preserve_existing=True),"HOLD_APPROVAL_IDENTITY_NOT_FULLY_VERIFIED")
    def test_actual_legacy_slot_moves_block_reuse(self):
        x=replace(self.t[0],slot=99)
        self.assertEqual(visual_disposition(x,self.v,preserve_existing=True),"HOLD_APPROVAL_IDENTITY_NOT_FULLY_VERIFIED")
    def test_actual_rejected_2159_retained_as_hold(self):
        x=next(x for x in self.t if x.native_key=="32a5b897")
        self.assertEqual(x.moment,"K00_22234")
        self.assertEqual(visual_disposition(x,self.v),"HOLD_REJECTED_NATIVE_KEY")
    def test_actual_rejected_span_different_key_needs_fresh_review(self):
        x=next(x for x in self.t if x.native_key=="32a5b897")
        y=replace(x,native_key="abcdef00",render_sha="a"*64,plan_sha="b"*64)
        self.assertEqual(visual_disposition(y,self.v),"HOLD_REJECTED_SPAN_NEEDS_FRESH_ACTUAL_REVIEW")
    def test_actual_approved_same_moment_not_blanket_deleted(self):
        good=next(x for x in self.t if x.native_key=="83a5a3da")
        bad=next(x for x in self.t if x.native_key=="08721d6e")
        self.assertEqual(good.moment,bad.moment)
        self.assertEqual(visual_disposition(good,self.v,preserve_existing=True),"LOCK_EXISTING_LEGACY_SLOT_ONLY")
        self.assertEqual(visual_disposition(bad,self.v),"HOLD_REJECTED_NATIVE_KEY")
    def test_actual_hero_readability_not_numeric100(self):
        r=self.f["reportedPhase"]["chorus"]
        self.assertEqual((r["shots"],r["readable_named"],r["visual_reject"]),(19,10,8))
        self.assertLess(r["readable_named"]*100,70*r["shots"])
        self.assertTrue(self.f["reportedHold"]["e7"]=="NOT_CERTIFIED")
        self.assertEqual(self.f["reportedHold"]["native_learned_store"],{"good_shots":36,"bad_shots":49})
    def test_actual_legacy_locked_slots_ledger_source_limits(self):
        good=tuple(x for x,v in zip(self.t,self.v) if v.decision=="APPROVED")
        l=Ledger(good)
        self.assertEqual(len(l.takes),23)
        self.assertLessEqual(l.total_overlap,MAX_TOTAL_OVERLAP_US)
    def test_actual_reported_repeat_reproduced_reservation(self):
        # Synthetic timeline instance uses actual reported repeated moment ID only;
        # not a fabricated reconstruction of unavailable failed-plan shots.
        self.assertEqual(self.f["reportedDryFailure"]["max_uses"],3)
        m=self.f["reportedRepeatMoment"]
        end=self.mk(9,m,0,200000);drop=self.mk(4,m,400000,600000);extra=self.mk(6,m,800000,1000000)
        l,_=Ledger().try_reserve(end); l,_=l.try_reserve(drop)
        n,r=l.try_reserve(extra)
        self.assertIsNone(n);self.assertEqual(r,"HOLD_MAX_USES")
        self.assertEqual(l.counts[m],2)
    def test_ledger_adjacent_rejected_even_out_of_order(self):
        l,_=Ledger().try_reserve(self.mk(5));n,r=l.try_reserve(self.mk(4,a=400000,b=600000))
        self.assertIsNone(n);self.assertEqual(r,"HOLD_ADJACENT_REPEAT")
    def test_ledger_duplicate_slot(self):
        l,_=Ledger().try_reserve(self.mk(1));n,r=l.try_reserve(self.mk(1,"OTHER",300000,500000))
        self.assertEqual(r,"HOLD_SLOT_ALREADY_RESERVED")
    def test_source_hash_prevents_alias_overlap(self):
        l,_=Ledger().try_reserve(self.mk(1,"ONE",0,200000))
        n,r=l.try_reserve(self.mk(3,"ALIAS",100000,290000))
        self.assertEqual(r,"HOLD_SOURCE_PAIR_OVERLAP")
    def test_distinct_source_allows_same_time(self):
        l,_=Ledger().try_reserve(self.mk(1,"ONE",0,200000))
        n,r=l.try_reserve(self.mk(3,"TWO",100000,290000,source="b"*64))
        self.assertEqual(r,"RESERVED");self.assertEqual(n.total_overlap,0)
    def test_ledger_total_overlap(self):
        ts=(self.mk(0,"A",0,140000),self.mk(2,"B",100000,240000),self.mk(4,"C",200000,340000))
        l=Ledger(ts)
        self.assertEqual(l.total_overlap,80000)
        n,r=l.try_reserve(self.mk(6,"D",300000,450000));self.assertEqual(r,"HOLD_TOTAL_OVERLAP")
    def test_ledger_direct_invalid_construction(self):
        with self.assertRaises(ValueError):Ledger((self.mk(0),self.mk(3,a=300000,b=500000),self.mk(6,a=700000,b=900000)))
    def test_selector_default_no_unsafe_fallback(self):
        a=self.mk(0,"A",0,200000);b=self.mk(2,"A",400000,600000);c=self.mk(4,"A",800000,1000000)
        l=Ledger((a,b))
        n,t,r,why=choose_candidate(l,[c],[],self.coverage(c))
        self.assertIs(n,l);self.assertIsNone(t);self.assertEqual(r,"HOLD_NO_ELIGIBLE_CANDIDATE")
    def test_selector_picks_next_ordered_unrejected_source(self):
        rejected=self.mk(0,"BAD",0,200000,key="11111111")
        a=replace(rejected,slot=2);b=self.mk(2,"NEW",400000,600000)
        l,t,r,why=choose_candidate(Ledger(),[a,b],[Visual(rejected,"REJECTED",True)],self.coverage(a,b))
        self.assertEqual(t,b);self.assertEqual(r,"CANDIDATE_UNREVIEWED");self.assertEqual(why,[("BAD","HOLD_REJECTED_NATIVE_KEY")])
    def test_unverified_review_range_cannot_pass(self):
        a=self.mk(0)
        l,t,r,why=choose_candidate(Ledger(),[a],[],[])
        self.assertIsNone(t);self.assertEqual(why[0][1],"HOLD_UNVERIFIED_SOURCE_RANGE")
    def test_outside_reviewed_range(self):
        a=self.mk(0)
        r=ReviewedRange(a.source_sha,a.moment,100000,200000,"d"*64,True)
        l,t,status,why=choose_candidate(Ledger(),[a],[],[r]);self.assertIsNone(t)
    def test_raw_defect_remains_blocked_even_different_render_approved(self):
        a=self.mk(0,key="aaaaaaaa",sig="a"*64)
        b=replace(a,native_key="bbbbbbbb",render_sha="b"*64)
        h=[Visual(a,"REJECTED",True,raw_source_defect=True),Visual(b,"APPROVED",True)]
        self.assertEqual(visual_disposition(b,h),"HOLD_RAW_SOURCE_DEFECT")
    def test_changed_render_requires_actual_fresh_review_and_new_key(self):
        a=self.mk(0,key="aaaaaaaa",sig="a"*64)
        b=replace(a,native_key="bbbbbbbb",render_sha="b"*64)
        h=[Visual(a,"REJECTED",True)]
        self.assertEqual(visual_disposition(b,h),"HOLD_REJECTED_SPAN_NEEDS_FRESH_ACTUAL_REVIEW")
        self.assertEqual(visual_disposition(b,h+[Visual(b,"APPROVED",True)]),"EXACT_RENDER_APPROVED")
    def test_same_short_native_key_rejected_cannot_relabel(self):
        a=self.mk(0,key="aaaaaaaa",sig="a"*64)
        b=replace(a,render_sha="b"*64)
        self.assertEqual(visual_disposition(b,[Visual(a,"REJECTED",True),Visual(b,"APPROVED",True)]),"HOLD_REJECTED_NATIVE_KEY")
    def test_numeric_box_does_not_grant_hero(self):
        a=self.mk(0,key="aaaaaaaa",sig="a"*64)
        r=visual_readiness_report([a],[Visual(a,"APPROVED",True,named_hero=False)])
        self.assertEqual(r["exact_visual_approved"],1)
        self.assertEqual(r["distinct_named_hero_moments"],0)
        self.assertFalse(r["chorus_70_pct"])
    def test_distinct_hero_fights_not_counted_by_repeat(self):
        ts=[self.mk(i*2,"H"+str(i),i*300000,i*300000+200000,key=f"{i:08x}",sig=f"{i:064x}") for i in range(8)]
        # 8 distinct hero moments but only one source-reviewed encounter.
        h=[Visual(t,"APPROVED",True,True,"same_encounter") for t in ts]
        r=visual_readiness_report(ts,h)
        self.assertEqual(r["distinct_named_hero_moments"],8)
        self.assertEqual(r["verified_fights"],1)
        self.assertFalse(r["minimum_8_hero_4_fights"])
    def test_synthetic_positive_still_never_certifies(self):
        ts=[self.mk(i*2,"H"+str(i),i*300000,i*300000+200000,key=f"{i:08x}",sig=f"{i:064x}") for i in range(8)]
        h=[Visual(t,"APPROVED",True,True,"fight"+str(i//2)) for i,t in enumerate(ts)]
        r=visual_readiness_report(ts,h)
        self.assertTrue(r["minimum_8_hero_4_fights"])
        self.assertTrue(r["chorus_70_pct"])
        self.assertFalse(r["native_e7"])
        self.assertFalse(r["publication_authorized"])
    def test_render_fingerprint_full_context_and_effects(self):
        shot={"ss":1,"t0":0,"t1":1,"speed":1,"focus":[.5,.5],"box":None,"mode":"cine","hue":"purple","trans":{"type":"cut"},"zoom":[1,1],"rot":[0,0],"shake":0,"bloom":.25}
        args=["a"*64,"b"*64,"c"*64,"d"*64]
        x=render_fingerprint(*args,shot)
        self.assertEqual(x,render_fingerprint(*args,dict(reversed(list(shot.items())))))
        self.assertNotEqual(x,render_fingerprint(*args,{**shot,"trans":{"type":"spin"}}))
        self.assertNotEqual(x,render_fingerprint(*args,{**shot,"zoom":[1,1.2]}))
        self.assertNotEqual(x,render_fingerprint(*args[:3],"e"*64,shot))
        self.assertNotEqual(x,render_fingerprint("f"*64,*args[1:],shot))
    def test_render_fingerprint_missing_context_or_effects_holds(self):
        with self.assertRaises(ValueError):render_fingerprint("a"*64,"b"*64,"c"*64,None,{})
        with self.assertRaises(ValueError):render_fingerprint("a"*64,"b"*64,"c"*64,"d"*64,{"ss":1})
    def test_malformed_time_fails(self):
        with self.assertRaises(ValueError):from_plan_row(0,"a"*64,{"ss":"nan","t0":0,"t1":1,"speed":1,"phase":"A","moment":"X"})
    def test_unsupported_raw_defect_claim_fails(self):
        with self.assertRaises(ValueError):Visual(self.mk(0),"APPROVED",True,raw_source_defect=True)

if __name__=="__main__":
    unittest.main(verbosity=2)
