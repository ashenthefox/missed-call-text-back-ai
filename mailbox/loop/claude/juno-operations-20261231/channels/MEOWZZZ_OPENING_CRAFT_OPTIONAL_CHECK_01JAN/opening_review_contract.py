"""Optional future hook craft review. No automated retention or publication claim."""
import re
CORE=(0,6,15,30,45,60)
OPTIONAL=(90,120)
SHA=re.compile(r"^[0-9a-f]{64}$")
KINDS={"character_action","contrast","group_scale","environment_first"}
def _sha(x):
    return isinstance(x,str) and SHA.fullmatch(x) is not None
def _words(x,n=5):
    return isinstance(x,str) and len(x.split())>=n
def review_opening(r):
    """Validate actual observed frame contact and a human craft decision.
    Thresholds are prospective editorial targets, not universal feed/retention
    thresholds. No score or automated inference from pixel movement."""
    if not isinstance(r,dict): return {"status":"HOLD_REVIEW_INCOMPLETE","reasons":["HOLD_REVIEW_OBJECT_MISSING"],"native_e7":False,"publication_authorized":False,"retention_predicted":False}
    reasons=[]
    if r.get("scope")!="NEW_PRIVATE_FUTURE_HOOK_REVIEW": reasons.append("HOLD_SCOPE_NOT_NEW_PRIVATE")
    if not _sha(r.get("actual_master_sha")) or r.get("actual_master_sha")!=r.get("expected_master_sha"):
        reasons.append("HOLD_MASTER_IDENTITY_MISMATCH")
    if r.get("source_fps")!=60 or r.get("output_fps")!=60 or type(r.get("decoded_contiguous_first_frames")) is not int or r["decoded_contiguous_first_frames"]<61:
        reasons.append("HOLD_EXACT_60FPS_CONTACT_NOT_PROVEN")
    if not isinstance(r.get("title"),str) or not r["title"].strip() or not _words(r.get("title_promise")):
        reasons.append("HOLD_TITLE_PROMISE_UNDOCUMENTED")
    if r.get("promise_kind") not in KINDS: reasons.append("HOLD_PROMISE_KIND_UNDOCUMENTED")
    if r.get("promise_kind")=="environment_first" and not _words(r.get("environment_first_reason"),8):
        reasons.append("HOLD_ENVIRONMENT_FIRST_RATIONALE_MISSING")
    if not isinstance(r.get("hero_applicable"),bool):
        reasons.append("HOLD_HERO_SCOPE_UNDOCUMENTED")
    if r.get("hero_applicable") is False and not _words(r.get("why_hero_not_applicable"),5):
        reasons.append("HOLD_NONHERO_SCOPE_RATIONALE_MISSING")
    frames=r.get("frames")
    if not isinstance(frames,list):
        return {"status":"HOLD_REVIEW_INCOMPLETE","reasons":reasons+["HOLD_CONTACT_MISSING"],"native_e7":False,"publication_authorized":False,"retention_predicted":False}
    ids=[x.get("frame") for x in frames if isinstance(x,dict)]
    if len(ids)!=len(frames) or not all(type(i) is int for i in ids) or len(set(ids))!=len(ids) or set(ids) not in (set(CORE),set(CORE+OPTIONAL)):
        reasons.append("HOLD_REQUIRED_CONTACT_FRAMES_MISSING_OR_DUPLICATE")
    else:
        for x in frames:
            i=x["frame"]
            if x.get("timestamp_us")!=round(i*1_000_000/60) or x.get("actual_pts_verified") is not True:
                reasons.append("HOLD_CONTACT_PTS_NOT_VERIFIED");break
        if not all(x.get("human_observed") is True and _words(x.get("observation")) for x in frames):
            reasons.append("HOLD_ACTUAL_HUMAN_FRAME_REVIEW_MISSING")
    valid=[x for x in frames if isinstance(x,dict) and type(x.get("frame")) is int]
    def earliest(field):
        a=[x["frame"] for x in valid if x.get(field) is True]
        return min(a) if a else None
    subject=earliest("subject_recognizable")
    promise=earliest("title_promise_visible")
    context=earliest("action_or_meaningful_context")
    hero=earliest("hero_identity_grounded")
    if subject is None or subject>30: reasons.append("HOLD_SUBJECT_NOT_VISIBLY_RECOGNIZABLE_BY_HALF_SECOND")
    if promise is None or promise>30: reasons.append("HOLD_TITLE_PROMISE_NOT_VISIBLY_GROUNDED_BY_HALF_SECOND")
    if context is None or context>=60: reasons.append("HOLD_ACTION_OR_MEANINGFUL_CONTEXT_NOT_VISIBLE_BEFORE_ONE_SECOND")
    if r.get("hero_applicable") is True and (hero is None or hero>30):
        reasons.append("HOLD_APPLICABLE_HERO_NOT_GROUNDED_BY_HALF_SECOND")
    if r.get("hero_applicable") is True:
        basis=r.get("hero_identity_basis")
        if basis not in ("visible_name_tag","source_grounded_named_context"): reasons.append("HOLD_HERO_IDENTITY_BASIS_UNVERIFIED")
        if basis=="source_grounded_named_context" and not _words(r.get("source_identity_evidence"),8):
            reasons.append("HOLD_SOURCE_IDENTITY_EVIDENCE_MISSING")
        if basis=="visible_name_tag" and not any(x.get("frame",999)<=30 and x.get("name_state")=="readable" and x.get("hero_identity_grounded") is True for x in valid):
            reasons.append("HOLD_VISIBLE_NAME_TAG_NOT_ACTUALLY_READABLE")
    if any(x.get("hook_state") not in ("aligned_readable","absent_intentional","intentional_fade_readable") for x in valid):
        reasons.append("HOLD_STALE_OR_UNREADABLE_HOOK")
    if any(x.get("name_state") not in ("readable","not_applicable","not_present","unclear_not_relied_on") for x in valid):
        reasons.append("HOLD_RELEVANT_NAME_OBSCURED")
    if any(x.get("subject_visibility") not in ("usable","intentional_brief_motion") for x in valid if x.get("frame",999)<=30):
        reasons.append("HOLD_EARLY_SUBJECT_CLIPPED_OR_UNREADABLE")
    if r.get("human_decision")!="PASS" or not _words(r.get("human_pass_reason"),10):
        reasons.append("HOLD_HUMAN_PASS_REASON_MISSING_OR_NOT_APPROVED")
    return {"status":"PASS_CRAFT_CHECK_ONLY" if not reasons else "HOLD_FUTURE_HOOK_REVIEW",
            "earliest_observed_sample_frame":{"subject":subject,"promise":promise,"action_or_context":context,"hero":hero},
            "earliest_observed_sample_sec":{k:(v/60 if v is not None else None) for k,v in {"subject":subject,"promise":promise,"action_or_context":context,"hero":hero}.items()},
            "limits":"Sampled observations, not exact continuous onset, no performance prediction or causal claim.",
            "reasons":list(dict.fromkeys(reasons)),"native_e7":False,"publication_authorized":False,"retention_predicted":False}
