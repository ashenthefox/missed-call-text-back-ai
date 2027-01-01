from opening_review_contract import *
import unittest,copy
def baseline():
    return {"scope":"NEW_PRIVATE_FUTURE_HOOK_REVIEW","actual_master_sha":"a"*64,"expected_master_sha":"a"*64,
            "source_fps":60,"output_fps":60,"decoded_contiguous_first_frames":121,
            "title":"Synthetic hero action title","title_promise":"Synthetic hero visibly begins a simulated task",
            "promise_kind":"character_action","hero_applicable":True,"hero_identity_basis":"visible_name_tag",
            "human_decision":"PASS","human_pass_reason":"Synthetic test reviewer reason deliberately not real media or publishing approval.",
            "frames":[{"frame":i,"timestamp_us":round(i*1_000_000/60),"actual_pts_verified":True,"human_observed":True,
                      "observation":"Synthetic contact observation for contract only.",
                      "subject_recognizable":True,"title_promise_visible":True,"action_or_meaningful_context":True,
                      "hero_identity_grounded":True,"hook_state":"aligned_readable","name_state":"readable","subject_visibility":"usable"} for i in CORE+OPTIONAL]}
class HookContractTests(unittest.TestCase):
    def checkhold(self,mut,reason):
        r=baseline();mut(r);x=review_opening(r);self.assertTrue(x["status"].startswith("HOLD"));self.assertIn(reason,x["reasons"]);self.assertFalse(x["publication_authorized"]);self.assertFalse(x["retention_predicted"])
    def test_synthetic_positive_no_release(self):
        x=review_opening(baseline());self.assertEqual(x["status"],"PASS_CRAFT_CHECK_ONLY");self.assertFalse(x["native_e7"]);self.assertFalse(x["publication_authorized"]);self.assertFalse(x["retention_predicted"])
    def test_existing_schedule_not_requalified(self):self.checkhold(lambda r:r.update(scope="ALREADY_SCHEDULED"),"HOLD_SCOPE_NOT_NEW_PRIVATE")
    def test_hash_mismatch(self):self.checkhold(lambda r:r.update(expected_master_sha="b"*64),"HOLD_MASTER_IDENTITY_MISMATCH")
    def test_30fps_source_held(self):self.checkhold(lambda r:r.update(source_fps=30),"HOLD_EXACT_60FPS_CONTACT_NOT_PROVEN")
    def test_short_decode_held(self):self.checkhold(lambda r:r.update(decoded_contiguous_first_frames=60),"HOLD_EXACT_60FPS_CONTACT_NOT_PROVEN")
    def test_missing_core_cell(self):self.checkhold(lambda r:r["frames"].pop(2),"HOLD_REQUIRED_CONTACT_FRAMES_MISSING_OR_DUPLICATE")
    def test_duplicate_cell(self):self.checkhold(lambda r:r["frames"].append(copy.deepcopy(r["frames"][0])),"HOLD_REQUIRED_CONTACT_FRAMES_MISSING_OR_DUPLICATE")
    def test_wrong_pts(self):self.checkhold(lambda r:r["frames"][2].update(timestamp_us=11),"HOLD_CONTACT_PTS_NOT_VERIFIED")
    def test_human_observation_missing(self):self.checkhold(lambda r:r["frames"][0].update(human_observed=False),"HOLD_ACTUAL_HUMAN_FRAME_REVIEW_MISSING")
    def test_delayed_subject(self):self.checkhold(lambda r:[x.update(subject_recognizable=False) for x in r["frames"] if x["frame"]<=30],"HOLD_SUBJECT_NOT_VISIBLY_RECOGNIZABLE_BY_HALF_SECOND")
    def test_delayed_title_promise(self):self.checkhold(lambda r:[x.update(title_promise_visible=False) for x in r["frames"] if x["frame"]<=30],"HOLD_TITLE_PROMISE_NOT_VISIBLY_GROUNDED_BY_HALF_SECOND")
    def test_context_only_at_one_second(self):self.checkhold(lambda r:[x.update(action_or_meaningful_context=False) for x in r["frames"] if x["frame"]<60],"HOLD_ACTION_OR_MEANINGFUL_CONTEXT_NOT_VISIBLE_BEFORE_ONE_SECOND")
    def test_delayed_named_hero(self):self.checkhold(lambda r:[x.update(hero_identity_grounded=False) for x in r["frames"] if x["frame"]<=30],"HOLD_APPLICABLE_HERO_NOT_GROUNDED_BY_HALF_SECOND")
    def test_armor_not_identity(self):self.checkhold(lambda r:r.update(hero_identity_basis="armor_guess"),"HOLD_HERO_IDENTITY_BASIS_UNVERIFIED")
    def test_source_identity_no_evidence(self):self.checkhold(lambda r:r.update(hero_identity_basis="source_grounded_named_context"),"HOLD_SOURCE_IDENTITY_EVIDENCE_MISSING")
    def test_named_tag_unreadable(self):self.checkhold(lambda r:[x.update(name_state="not_present") for x in r["frames"] if x["frame"]<=30],"HOLD_VISIBLE_NAME_TAG_NOT_ACTUALLY_READABLE")
    def test_stale_overlay(self):self.checkhold(lambda r:r["frames"][2].update(hook_state="stale_or_wrong"),"HOLD_STALE_OR_UNREADABLE_HOOK")
    def test_obscured_name(self):self.checkhold(lambda r:r["frames"][3].update(name_state="obscured"),"HOLD_RELEVANT_NAME_OBSCURED")
    def test_clipped_subject(self):self.checkhold(lambda r:r["frames"][1].update(subject_visibility="clipped"),"HOLD_EARLY_SUBJECT_CLIPPED_OR_UNREADABLE")
    def test_no_human_pass(self):self.checkhold(lambda r:r.update(human_decision="HOLD"),"HOLD_HUMAN_PASS_REASON_MISSING_OR_NOT_APPROVED")
    def test_environment_first_rationale_required(self):self.checkhold(lambda r:r.update(promise_kind="environment_first"),"HOLD_ENVIRONMENT_FIRST_RATIONALE_MISSING")
    def test_environment_first_positive(self):
        r=baseline();r.update(promise_kind="environment_first",hero_applicable=False,why_hero_not_applicable="Environment is the explicit title subject.",environment_first_reason="Synthetic environmental geometry immediately illustrates the central source premise here.")
        for x in r["frames"]:x.update(hero_identity_grounded=False,name_state="not_applicable")
        x=review_opening(r);self.assertEqual(x["status"],"PASS_CRAFT_CHECK_ONLY");self.assertIsNone(x["earliest_observed_sample_sec"]["hero"])
    def test_no_fake_exemption(self):self.checkhold(lambda r:r.update(hero_applicable=False),"HOLD_NONHERO_SCOPE_RATIONALE_MISSING")
    def test_malformed_no_crash(self):self.checkhold(lambda r:r.update(decoded_contiguous_first_frames="121"),"HOLD_EXACT_60FPS_CONTACT_NOT_PROVEN")
if __name__=="__main__":unittest.main(verbosity=2)
