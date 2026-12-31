from pathlib import Path
import hashlib,json,csv
p=Path(__file__).resolve().parent;n=p/'03_WORK/NATIVE_TECHNICAL'
sha=lambda x:hashlib.sha256(x.read_bytes()).hexdigest()
src=list(csv.DictReader((p/'15_ORIGINAL_SLATE_EVIDENCE_AND_MOTIVE_MATRIX.tsv').open(),delimiter='\t'))
# Parallel scope: genuine stock source, explicit fictional controller or staged codec. No actual actor/client claims.
plans=[
('10_NARRATION_READABILITY_PASS.md','documentary conditional','World generator versus normal world lookup, actual display and traversal','NATIVE_BETA_JAVA8_REPLAY_RECEIPT.json;ROOT_BETA_FINITE_LOOKUP_DOMAIN_RECEIPT.json;beta_render_history/NATIVE_BETA_RENDER_CACHE_HISTORY_RECEIPT.json'),
('12_SEQUEL/BEYOND_NATIVE_CACHE_LIFECYCLE_REVISION.md','documentary conditional','Resident cache identity changes after explicit diagnostic unload','beta_beyond_lifecycle/NATIVE_BETA_BEYOND_CACHE_LIFECYCLE_RECEIPT.json'),
('21_THIRD_FILM/02_ORIGINAL_SCRIPT_AND_CONDITIONAL_SHOTS.md','declared fiction + stock test','One-use fictional event ticket creates a new native event, not old queue recovery','wrong_world_tick_research/NATIVE_WRONG_WORLD_TICK_MECHANICS_RECEIPT.json;wrong_world_authored_fixture/NATIVE_AUTHORED_DISCARDED_SIGNAL_FIXTURE_RECEIPT.json'),
('23_FOURTH_FILM/02_ORIGINAL_ARCHIVE_SCRIPT_AND_SHOT_PLAN.md','declared fiction + stock saved metadata','Map ID archive namespace and edition/source provenance','halastair_map_research/NATIVE_MAP_ARCHIVE_IDENTITY_RECEIPT.json'),
('25_FIFTH_FILM/02_ORIGINAL_ROSTER_SCRIPT_AND_CONDITIONAL_SHOTS.md','declared fiction + stock key store','Record key vs absent live entity, explicit one-use authored tally','fifth_scoreboard_research/NATIVE_SCORE_HOLDER_ARCHIVE_RECEIPT.json;fifth_authored_ledger_fixture/NATIVE_AUTHORED_TWO_BIN_LEDGER_RECEIPT.json'),
('27_SIXTH_FILM/02_ORIGINAL_ROUTE_SCRIPT_AND_CONDITIONAL_SHOTS.md','declared fiction + native authored block state','Finite authored route rule responds to specific input rather than identity','sixth_authored_route_fixture/NATIVE_AUTHORED_ROUTE_FIXTURE_RECEIPT.json'),
('28_SEVENTH_FILM/02_ORIGINAL_MOSAIC_SCRIPT_AND_CONDITIONAL_SHOTS.md','declared fiction artwork metaphor','Consent and conservation through marked artwork transfers; no physical injury','seventh_authored_mosaic_fixture/NATIVE_AUTHORED_MOSAIC_FIXTURE_RECEIPT.json'),
('29_EIGHTH_FILM/02_ORIGINAL_VISIBILITY_SCRIPT_AND_CONDITIONAL_SHOTS.md','declared fiction + stock source-derived branch','Team rules change potential label display, not person or score existence','eighth_team_visibility_research/NATIVE_TEAM_VISIBILITY_RECEIPT.json'),
('30_NINTH_FILM/02_ORIGINAL_GARDEN_SCRIPT_AND_CONDITIONAL_SHOTS.md','declared fiction + separate actual stock callback','Ordinary grass locality vs explicit separate garden display controller','ninth_stock_ecology_research/NATIVE_GRASS_STOCK_RECEIPT.json;ninth_authored_ecology_fixture/NATIVE_AUTHORED_GARDEN_FIXTURE_RECEIPT.json'),
('31_TENTH_FILM/02_ORIGINAL_DOG_PROVENANCE_SCRIPT_AND_CONDITIONAL_SHOTS.md','declared fiction + actual historical and staged modern codecs','Pet owner and animal identity vs matched display fields and authored pen assignments','tenth_stock_dog_research/NATIVE_BETA_WOLF_RECEIPT.json;tenth_stock_dog_research/NATIVE_MODERN_WOLF_METADATA_CODEC_RECEIPT.json;tenth_authored_shelter_fixture/NATIVE_AUTHORED_SHELTER_LEDGER_RECEIPT.json'),
('32_ELEVENTH_FILM/02_ORIGINAL_VOID_QUERY_SCRIPT_AND_CONDITIONAL_SHOTS.md','documentary conditional','Raw vertical light accessor clamped vs air and geometric queries','eleventh_stock_void_research/NATIVE_VERTICAL_QUERY_RECEIPT.json'),
('33_TWELFTH_FILM/02_ORIGINAL_PRESENCE_SCRIPT_AND_CONDITIONAL_SHOTS.md','controlled stock diagnostic with optional declared fiction framing','Native registered passive entity vs synthetic listener payload','twelfth_stock_presence_research/NATIVE_PASSIVE_PRESENCE_RECEIPT.json'),
('34_THIRTEENTH_FILM/02_ORIGINAL_ORIENTATION_SCRIPT_AND_CONDITIONAL_SHOTS.md','controlled stock diagnostic with optional declared fiction framing','Direct look helper rotation vs separate clear/blocked eye ray and absent AI target','thirteenth_stock_orientation_research/NATIVE_LOOK_ANGLE_RECEIPT.json')]
assert len(src)==len(plans)==13
rows=[]
for m,(script,mode,mechanism,files) in zip(src,plans):
 f=p/script;assert f.is_file()
 refs=[n/x for x in files.split(';')];assert all(q.is_file()for q in refs)
 rows.append({'order':int(m['order']),'exact_owner_title':m['owner_title'],'mode':mode,'distinct_causal_mechanism':mechanism,'script_or_director_plan':script,'script_sha256':sha(f),'native_receipts':[{'path':str(q.relative_to(p)),'sha256':sha(q)}for q in refs],'actual_client_footage_verified':False,'actual_final_voice_verified':False,'public_release':'HOLD'})
assert len({r['distinct_causal_mechanism']for r in rows})==13
assert all(r['public_release']=='HOLD'and not r['actual_client_footage_verified']for r in rows)
j={'original_order_source_sha256':sha(p/'15_ORIGINAL_SLATE_EVIDENCE_AND_MOTIVE_MATRIX.tsv'),'current_first_film_ledger_sha256':sha(p/'11_SHOT_AND_MEDIA_LEDGER_V8_CANDIDATE.json'),'titles_and_current_evidence':rows,'counts':{'ordered_titles':13,'conditional_script_or_director_plan':13,'titles_with_some_native_diagnostic_receipts':13,'actual_client_films_accepted':0,'final_voice_accepted':0,'public_release':0},'scope':'Private planning and native evidence status, not final films or completed title claims. First/second director plans include genuine client shots still missing. Fiction/controller/codec scope varies by title.'}
(p/'SLATE_CURRENT_SOURCE_AND_SCRIPT_STATUS_V1.json').write_text(json.dumps(j,indent=2)+'\n');print(j['counts'])
