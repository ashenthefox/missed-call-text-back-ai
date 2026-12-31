"""Verify private local recovery snapshot, safely restore into a new directory only."""
import argparse,hashlib,json,os,pathlib,stat,subprocess,sys,zipfile
P=pathlib.Path(__file__).resolve().parent
INDEX_SHA='85cf741f08930c1104caba484129f06100da9b31d468e474134f2d2d74eab9fb'
sha=lambda b:hashlib.sha256(b).hexdigest()
def require(x,m):
 if not x:raise ValueError(m)
def safe(name):
 p=pathlib.PurePosixPath(name)
 require(bool(name) and not p.is_absolute() and '..' not in p.parts and '\\' not in name and ':' not in name and name==str(p),'unsafe archive path '+name)
 return p
def index():
 path=P/'RECOVERY_INDEX.json';require(sha(path.read_bytes())==INDEX_SHA,'frozen index hash')
 d=json.loads(path.read_text());require(d['publication_hold'] and d['native_client_shots_missing']==12 and len(d['archives'])==d['archive_count'],'index state')
 require(len({a['path'] for a in d['archives']})==d['archive_count'],'duplicate archives')
 return d
def archive_path(root,rel):
 p=root.joinpath(*safe(rel).parts);require(p.is_file() and not p.is_symlink() and p.resolve().is_relative_to(root.resolve()),'archive absent or redirected '+rel);return p
def verify_archive(root,a):
 p=archive_path(root,a['path']);require(p.stat().st_size==a['bytes'] and sha(p.read_bytes())==a['sha256'],'archive digest drift '+a['path'])
 with zipfile.ZipFile(p) as z:
  names=set()
  for i in z.infolist():
   if i.is_dir():
    safe(i.filename.rstrip('/'));continue
   safe(i.filename);require(i.filename not in names,'duplicate member')
   require(stat.S_IFMT(i.external_attr>>16) not in (stat.S_IFLNK,stat.S_IFCHR,stat.S_IFBLK,stat.S_IFIFO,stat.S_IFSOCK),'nonregular zip entry')
   names.add(i.filename);require(i.filename in a['member_sha256'],'unmanifested member')
   b=z.read(i);h=a['member_sha256'][i.filename];require(len(b)==h['bytes'] and sha(b)==h['sha256'],'member digest drift '+i.filename)
  require(names==set(a['member_sha256']) and len(names)==a['members'] and z.testzip() is None,'exact member set or CRC mismatch')
 return p
ORDER=[
'core_current','fallback_text','rollback_v4','production_candidate','production_v7_overlay','production_v8_overlay','production_v9_historical_overlay','production_v10_current_overlay','latest_catalogue','phone_graphics','narrative_qa','language_qa',
'native_baseline_source','native_features_source','native_cache_source','native_formation_source','observer_current','frame_input_qa','payoff_v1','payoff_v2','opening_formation','native_beyond_source','packaging_beyond','beyond_diagrams','full_visual_catalogue',
'third_story_qa','native_third_stock_source','third_authored_fixture_source','third_script_fixture','third_fixture_graphics','fourth_static_story','native_map_source','fourth_native_script','fourth_map_graphics','association_relaunch','voice_qa','native_scoreboard_source','fifth_roster_qa','sixth_seventh_static','fifth_authored_source','fifth_authored_link','sixth_route_source','sixth_route_link','sixth_route_graphic','fifth_authored_graphic','console_snapshot','modern_direct_analysis','seventh_native_source','seventh_script_graphic','eighth_native_source','eighth_static','eighth_graphic_link','ninth_stock_source','ninth_authored_source','ninth_script_graphic','tenth_stock_codec_source','tenth_authored_source','tenth_script_graphic','eleventh_stock_source','eleventh_script_graphic','twelfth_stock_source','twelfth_script_graphic','thirteenth_stock_source','thirteenth_script_graphic','mid_tranche_analysis','expanded_beta_source','slate_v2_historical','bridge_v2_historical','v9_correction','modern_matched_source','modern_matched_replay','bridge_v3_current','native_tracking_source','native_tracking_cap_replay','native_distance_capture_qa','craft_coverage_current','native_frustum_source','native_frustum_capture_qa','series_architecture_vo_interview','native_baseline_raw','native_features_raw','native_cache_raw','native_formation_raw','native_beyond_raw','native_map_raw','native_scoreboard_raw','fifth_authored_raw','eighth_native_raw','tenth_wolf_raw','tenth_shelter_raw','expanded_beta_raw','modern_matched_raw','native_tracking_raw']
ORDER= [x for x in ORDER if not x.endswith('_raw')]+['quiet_pivot_source', 'geometry_raw_link', 'native_geometry_phonefirst', 'native_column_chunk_source', 'v11_claim_timing_spoke_source', 'production_v11_current_overlay', 'bridge_v4_current', 'prior_index_R9']+[x for x in ORDER if x.endswith('_raw')]+['native_geometry_raw', 'native_column_chunk_raw', 'native_density_mixed_raw']
ORDER=[x for x in ORDER if not x.endswith('_raw')]+['native_density_shape_source', 'native_jagged_noise_source', 'native_heldout_noise_source', 'production_v12_optional_overlay', 'v12_falsifier_craft_source', 'prior_index_R10']+[x for x in ORDER if x.endswith('_raw')]+['native_density_shape_raw', 'native_interpolation_support_mixed_raw', 'native_operand_chain_mixed_raw', 'native_operand_leaf_mixed_raw', 'native_heldout_noise_raw']
ORDER=[x for x in ORDER if not x.endswith('_raw')]+['bridge_v5_dual_current', 'native_beta_scheduler_helpers_source', 'r12_capture_craft_coverage_source', 'underreviewed_snapshot_v4', 'underreviewed_12b_snapshot_v1', 'r12_source_analysis_linkage', 'prior_index_R11']+[x for x in ORDER if x.endswith('_raw')]
ORDER=[x for x in ORDER if not x.endswith('_raw')]+['native_beta42_stage_save_source', 'native_beta42_stage_capture_qa', 'native_beta1_s05_stage_save_source', 'native_beta1_s05_stage_capture_qa', 'production_v13_optional_phone_scope', 'prior_index_R12']+[x for x in ORDER if x.endswith('_raw')]+['native_beta42_staged_saves_raw', 'native_beta1_s05_staged_saves_raw']
ORDER=[x for x in ORDER if not x.endswith('_raw')]+['bridge_v6_triple_current', 'modern_full_save_hold_source', 'r14_modern_voice_craft_scope', 'underreviewed_12b_snapshot_v3', 'prior_index_R13']+[x for x in ORDER if x.endswith('_raw')]
ORDER=[x for x in ORDER if not x.endswith('_raw')]+['third_native_station_source', 'third_native_station_capture_qa', 'sixth_native_depot_source', 'sixth_native_depot_capture_qa', 'seventh_native_gallery_source', 'seventh_native_gallery_capture_qa', 'r15_current_research_source', 'creator_craft_direct_v1', 'prior_index_R14']+[x for x in ORDER if x.endswith('_raw')]+['third_native_station_save_raw', 'sixth_native_depot_save_raw', 'seventh_native_gallery_save_raw']
ORDER=[x for x in ORDER if not x.endswith('_raw')]+['ninth_native_garden_source', 'ninth_native_garden_capture_qa', 'eleventh_native_station_source', 'eleventh_native_station_capture_qa', 'r16_current_research_source', 'spoke_native_catalogue_batch1', 'routine25_current_source', 'r16_series_continuity_voice_scope', 'prior_index_R15']+[x for x in ORDER if x.endswith('_raw')]+['ninth_native_garden_save_raw', 'eleventh_native_station_save_raw']
ORDER=[x for x in ORDER if not x.endswith('_raw')]+['twelfth_native_station_source', 'twelfth_native_station_capture_qa', 'thirteenth_native_station_source', 'thirteenth_native_station_capture_qa', 'r17_current_research_source', 'r17_campaign_stage_scope_v1', 'prior_index_R16']+[x for x in ORDER if x.endswith('_raw')]+['twelfth_native_station_save_raw', 'thirteenth_native_station_save_raw']
ORDER=[x for x in ORDER if not x.endswith('_raw')]+['third_exterior_variant_source', 'third_exterior_variant_capture_qa', 'ninth_house_variant_source', 'ninth_house_variant_capture_qa', 'r18_campaign_variant_scope_v3', 'ninth_house_chart_pre_r18_pointer', 'prior_index_R17']+[x for x in ORDER if x.endswith('_raw')]+['third_exterior_variant_save_raw', 'ninth_house_variant_save_raw']
ORDER=[x for x in ORDER if not x.endswith('_raw')]+['sixth_destination_variant_source', 'sixth_destination_variant_capture_qa', 'seventh_transfer_variant_source', 'seventh_transfer_variant_capture_qa', 'r19_campaign_variant_scope_v5', 'r19_research_scope', 'prior_index_R18']+[x for x in ORDER if x.endswith('_raw')]+['sixth_destination_variant_save_raw', 'seventh_transfer_variant_save_raw']
ORDER=[x for x in ORDER if not x.endswith('_raw')]+['bridge_v7_campaign_paired', 'paired_capture_provenance_source', 'beta_onset_topology_source', 'beta_onset_topology_cold_proof', 'genre_density_cold_proof', 'eleventh_safe_landing_variant_source', 'eleventh_safe_landing_variant_capture_qa', 'tenth_historical_wolf_base_source', 'tenth_historical_wolf_base_capture_qa', 'r20_campaign_supplemental_base_v7', 'r20_research_scope', 'old_spoke_all67_source', 'routine25_complete_source', 'prior_index_R19']+[x for x in ORDER if x.endswith('_raw')]+['eleventh_safe_landing_variant_save_raw', 'tenth_historical_wolf_base_save_raw']
ORDER=[x for x in ORDER if not x.endswith('_raw')]+['beta_axis_optional_pair_source', 'beta_axis_optional_pair_capture_qa', 'beta_finite_boundary_pair_source', 'beta_finite_boundary_pair_capture_qa', 'r21_campaign_optional_pairs_v9', 'beta_render_option_telemetry_source', 'beta_render_option_telemetry_cold', 'old_spoke_all67_exact_dates_v2', 'old_spoke_all67_exact_dates_cold', 'r21_research_scope', 'prior_index_R20']+[x for x in ORDER if x.endswith('_raw')]+['beta_axis_optional_pair_save_raw', 'beta_finite_boundary_pair_save_raw']
ORDER=[x for x in ORDER if not x.endswith('_raw')]+['modern_finite_fade_lerp_source', 'modern_finite_fade_lerp_cold_qa', 'r22_current_research_scope', 'r22_original_v4_v5_director_contrast', 'r22_optional_v5_chunks_relaunch_scope', 'modern_seven_stratified_direct_source', 'prior_index_R21']+[x for x in ORDER if x.endswith('_raw')]
ORDER=[x for x in ORDER if not x.endswith('_raw')]+['modern_heldout_lerp_extension_source', 'modern_heldout_lerp_extension_cold_qa', 'old_spoke_cadence_offgrid_partial_source', 'old_spoke_offgrid_live_full_source', 'r23_current_research_scope', 'prior_index_R22']+[x for x in ORDER if x.endswith('_raw')]
ORDER=[x for x in ORDER if not x.endswith('_raw')]+['modern_lerp_axis_falsification_source', 'modern_lerp_axis_falsification_cold_qa', 'modern_axis_higher_level_cold_qa', 'dynamic_candidate_gate_source', 'spoke_offgrid_companion_v2', 'dynamic_spoke_cold_qa', 'r24_research_observed_date_scope', 'prior_index_R23']+[x for x in ORDER if x.endswith('_raw')]+['modern_axis_higher_level_mixed_raw']
def verify_all(root,d):
 root=root.resolve();results=[]
 for a in d['archives']:
  verify_archive(root,a);results.append(a['path'])
 base=root/d['core_required_baseline_path']
 for rel,h in d['core_required_baseline_hashes'].items():
  p=archive_path(base,rel);require(sha(p.read_bytes())==h,'core baseline hash')
 for n,h in d['core_external_owner_dependencies'].items():
  p=archive_path(root/'RECOVERED_30DEC/EXACT_MISSING_SOURCES',n);require(sha(p.read_bytes())==h['sha256'],'external baseline')
 return {'archives_verified':len(results),'members_verified':sum(a['members'] for a in d['archives']),'core_baseline_files_verified':len(d['core_required_baseline_hashes']),'external_owner_dependencies_verified':len(d['core_external_owner_dependencies']),'release':'HOLD','actual_client_verified':False}
def restore(root,d,out,include_raw=False,core=False):
 root=root.resolve();out=out.absolute();require(not out.exists() and not out.is_symlink(),'fresh output required')
 verify_all(root,d);out.mkdir(parents=True)
 chosen=[a for role in ORDER if include_raw or not role.endswith('_raw') for a in d['archives'] if a['role']==role]
 paths={}
 for a in chosen:
  p=archive_path(root,a['path']);dest=out/a['role'];require(not dest.exists(),'role conflict');dest.mkdir()
  with zipfile.ZipFile(p) as z:
   for name in a['member_sha256']:
    q=dest.joinpath(*safe(name).parts);q.parent.mkdir(parents=True,exist_ok=True)
    require(not q.exists(),'refusing overwrite');q.write_bytes(z.read(name))
  for name,h in a['member_sha256'].items():require(sha((dest/name).read_bytes())==h['sha256'],'restored hash')
  paths[a['role']]=str(dest)
 if core:
  cmd=[sys.executable,str(out/'core_current/restore_overlay.py'),'--baseline',str(root/d['core_required_baseline_path']),'--missing-sources',str(root/'RECOVERED_30DEC/EXACT_MISSING_SOURCES'),'--output',str(out/'fresh_actual_engine')]
  subprocess.run(cmd,check=True)
  paths['fresh_actual_engine']=str(out/'fresh_actual_engine')
 receipt={'restored_roles':list(paths),'native_raw_included':include_raw,'core_restore_requested':core,'release':'HOLD','actual_client_verified':False}
 (out/'RESTORE_INDEX_RECEIPT.json').write_text(json.dumps(receipt,indent=2)+'\n')
 return receipt
if __name__=='__main__':
 a=argparse.ArgumentParser(description=__doc__);a.add_argument('--root',type=pathlib.Path,required=True);g=a.add_mutually_exclusive_group(required=True);g.add_argument('--verify',action='store_true');g.add_argument('--plan',action='store_true');g.add_argument('--restore',type=pathlib.Path);a.add_argument('--include-native-raw',action='store_true');a.add_argument('--restore-core',action='store_true');q=a.parse_args();d=index()
 if q.plan:print(json.dumps({'restore_order':ORDER,'native_raw_opt_in':True,'core_restore_opt_in':True,'release':'HOLD'},indent=2))
 elif q.verify:print(json.dumps(verify_all(q.root,d),indent=2))
 else:print(json.dumps(restore(q.root,d,q.restore,q.include_native_raw,q.restore_core),indent=2))
