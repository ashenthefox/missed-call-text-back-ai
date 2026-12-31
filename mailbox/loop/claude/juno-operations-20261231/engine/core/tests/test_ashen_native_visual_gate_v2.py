"""Adversarial synthetic TEST fixtures, never presented as native observations."""
import copy,datetime,hashlib,json,pathlib,shutil,struct,subprocess,sys,tempfile,unittest
R=pathlib.Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from CREATIVE_BRAIN import ashen_native_visual_gate_v2 as V
class Strict(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp=tempfile.TemporaryDirectory();cls.root=pathlib.Path(cls.tmp.name);cls.counter=0
        cls.base_scope={'build_id':'26.3-pre-2','build_sha256':'a'*64,'seed':42,'dimension':'overworld',
                        'debug_flag':True,'world_session_id':'fake-debug-session','axis':'x','direction':1}
        cls.mapping=cls.doc('state-map',{'build_sha256':'a'*64,'ids':{'0':'minecraft:air','1':'minecraft:stone'}})
        f3=cls.record('F03',[0,64,0]);f3['settings']=[cls.visual(f3,8),cls.visual(f3,16)]
        f4=cls.record('F04',[0,64,0]);f4['region']=cls.geometry(f4,'present')
        ctl=cls.record('fresh-control',[0,64,0]);ctl['scope']['debug_flag']=False;ctl['scope']['world_session_id']='synthetic-independent-control'
        ctl['visual']=cls.visual(ctl,16);ctl['region']=cls.geometry(ctl,'present');f4['fresh_control']=ctl
        f5=cls.record('F05',[16,64,0]);f5['visual']=cls.visual(f5,16);f5['region']=cls.geometry(f5,'present')
        f6=cls.record('F06',[32,64,0]);f6['visual']=cls.visual(f6,16);f6['region']=cls.geometry(f6,'absent')
        re=cls.record('F06-reappearance',[48,64,0]);re['visual']=cls.visual(re,16);re['region']=cls.geometry(re,'present');f6['reappearance']=re
        # Deliberately forged labels are a test of the boundary: even perfect fixture
        # bytes/metadata cannot grant actual client authentication or certification.
        cls.candidate={'schema':V.SCHEMA,'publication_hold':True,'native_certification':False,'synthetic_fixture':False,
                       'claim_scope':V.CLAIM_SCOPE,'receipts':[f3,f4,f5,f6]}
    @classmethod
    def tearDownClass(cls):cls.tmp.cleanup()
    @classmethod
    def raw(cls,name,data,suffix):
        cls.counter+=1;p=cls.root/(name+'-'+str(cls.counter)+suffix);p.write_bytes(data);return {'path':p.name,'sha256':V.file_sha(p)}
    @classmethod
    def doc(cls,name,o):return cls.raw(name,json.dumps(o).encode(),'.json')
    @classmethod
    def record(cls,name,a,parent=None):
        cls.counter+=1
        if parent is None:r={'scope':copy.deepcopy(cls.base_scope),'anchor':a,'camera':{'position':[a[0]+.5,a[1]+1.5,a[2]+.5],'yaw_deg':90,'pitch_deg':0,'fov_deg':70}}
        else:r={k:copy.deepcopy(parent[k]) for k in ('scope','anchor','camera')}
        return {**r,'source_kind':V.SOURCE,'synthetic_fixture':False,'capture_id':'fixture-'+name+'-'+str(cls.counter),'receipt_id':name}
    @classmethod
    def linked(cls,r):return {k:r[k] for k in ('scope','anchor','camera','source_kind','synthetic_fixture','capture_id')}
    @classmethod
    def chunks(cls,r):
        a=r['anchor'];return [[a[0]//16,a[2]//16],[a[0]//16+1,a[2]//16]]
    @classmethod
    def visual(cls,parent,dist):
        r=cls.record('visual',parent['anchor'],parent);r.update(requested_render_distance=dist,actual_render_distance=dist)
        # File is verifiably valid synthetic media, not actual Minecraft footage.
        cls.counter+=1;p=cls.root/('synthetic-'+str(cls.counter)+'.mp4')
        color='0x%06x'%((cls.counter*1193046)%0xffffff)
        z=subprocess.run(['ffmpeg','-v','error','-y','-f','lavfi','-i',f'color=c={color}:s=32x32:r=2','-t','3','-c:v','libx264','-pix_fmt','yuv420p',str(p)],capture_output=True)
        if z.returncode:raise RuntimeError(z.stderr.decode())
        r['frame_media']={'path':p.name,'sha256':V.file_sha(p)}
        d=V.decoded_media(p)
        t=datetime.datetime(2026,12,30,tzinfo=datetime.timezone.utc)+datetime.timedelta(seconds=cls.counter*10)
        end=t+datetime.timedelta(seconds=3)
        r['frame_log']=cls.doc('frame-log',{**cls.linked(r),'actual_render_distance':dist,'media_sha256':r['frame_media']['sha256'],'fps':2,
            'frame_count':6,'duration_seconds':3,'start_utc':t.isoformat(),'end_utc':end.isoformat(),
            'frames':[{'index':i,'delta_ms':500,'frame_sha256':h} for i,h in enumerate(d['hashes'])]})
        chunks=cls.chunks(r);setsha=V.object_sha(sorted(chunks))
        for n,ts in [('load_before',t),('load_after',end)]:
            r[n]=cls.doc(n,{**cls.linked(r),'actual_render_distance':dist,'pending_chunks':0,'load_complete':True,
                'loaded_chunks':chunks,'chunk_set_sha256':setsha,'captured_utc':ts.isoformat()})
        return r
    @classmethod
    def geometry(cls,parent,classification):
        r=cls.record('geometry',parent['anchor'],parent);r['state_map']=cls.mapping
        r['formation']={'definition':'TEST FIXTURE recognizable formation', 'definition_sha256':hashlib.sha256(b'TEST FIXTURE recognizable formation').hexdigest(),'classification':classification}
        val=1 if classification=='present' else 0
        r['region_raw']=cls.raw('raw-states',struct.pack('<8I',*([val]*8)),'.states')
        a=r['anchor'];chunks=cls.chunks(r)
        r['region_receipt']=cls.doc('native-region',{**cls.linked(r),'stage':V.STAGE,'native_loaded':True,'readback_method':'independent_world_block_readback',
            'chunk_set_sha256':V.object_sha(sorted(chunks)),'min_block':a,'max_block':[v+1 for v in a],'state_count':8,
            'raw_sha256':r['region_raw']['sha256'],'encoding':'uint32_le_state_ids','state_id_counts':{str(val):8},
            'block_counts':{'minecraft:stone' if val else 'minecraft:air':8},'formation':r['formation']})
        return r
    def run_candidate(self,modifier=None):
        x=copy.deepcopy(self.candidate)
        if modifier:modifier(x)
        q=V.strict_check(x,self.root)
        for k in ('accepted_native','native_certification','publication_authorized','actual_client_independently_verified','release_promotion_allowed'):
            self.assertFalse(q[k])
        self.assertTrue(q['publication_hold'])
        return q
    def error(self,modifier,needle):
        q=self.run_candidate(modifier);self.assertEqual(q['status'],'HELD_INVALID_CANDIDATE');self.assertTrue(any(needle in e for e in q['errors']),q)
    def test_forged_valid_synthetic_fixture_never_accepted_or_certified(self):
        q=self.run_candidate()
        self.assertEqual(q['errors'],[],q)
        self.assertEqual(q['status'],'STRUCTURAL_MATCH_ONLY_HELD_FOR_INDEPENDENT_ACTUAL_CLIENT_VERIFICATION')
        self.assertEqual(q['stable_render_distances'],[8,16]);self.assertTrue(q['reappearance_falsifies_simple_monotonic_cutoff'])
    def test_juno_actual_strict_command(self):
        ref=self.doc('candidate-fixture',self.candidate);path=self.root/ref['path']
        raw=subprocess.check_output([sys.executable,str(R/'JUNO_V10_4.py'),'--ashen-native-visual-proof-v2',str(path),str(self.root)],cwd=R)
        q=json.loads(raw);self.assertEqual(q['status'],'STRUCTURAL_MATCH_ONLY_HELD_FOR_INDEPENDENT_ACTUAL_CLIENT_VERIFICATION')
        self.assertFalse(q['accepted_native']);self.assertFalse(q['native_certification']);self.assertTrue(q['publication_hold'])
        bad=copy.deepcopy(self.candidate);bad['synthetic_fixture']=True;r=self.doc('explicit-synthetic',bad)
        proc=subprocess.run([sys.executable,str(R/'JUNO_V10_4.py'),'--ashen-native-visual-proof-v2',str(self.root/r['path']),str(self.root)],capture_output=True,text=True)
        self.assertEqual(proc.returncode,1);self.assertEqual(json.loads(proc.stdout)['status'],'HELD_INVALID_CANDIDATE')
    def test_synthetic_explicit_rejected(self):
        self.error(lambda q:q.update(synthetic_fixture=True),'synthetic fixture')
        self.error(lambda q:q['receipts'][0].update(synthetic_fixture=True),'synthetic/non-native')
    def test_false_promoted_rejected(self):self.error(lambda q:q.update(native_certification=True),'false promotion')
    def test_duplicate_receipts_reject(self):self.error(lambda q:q['receipts'].__setitem__(1,q['receipts'][0]),'Duplicate/unknown')
    def test_scope_and_exact_pose(self):
        self.error(lambda q:q['receipts'][1]['scope'].update(dimension='the_end'),'exact build/seed/dimension')
        self.error(lambda q:q['receipts'][1]['scope'].update(seed=1337),'exact build/seed/dimension')
        self.error(lambda q:q['receipts'][1]['scope'].update(build_sha256='b'*64),'exact build/seed/dimension')
        self.error(lambda q:q['receipts'][1]['camera'].update(yaw_deg=91),'F03/F04 exact')
        self.error(lambda q:q['receipts'][1]['camera'].update(pitch_deg=5),'F03/F04 exact')
        self.error(lambda q:q['receipts'][1]['camera'].update(fov_deg=72),'F03/F04 exact')
        self.error(lambda q:q['receipts'][1].update(anchor=[1,64,0]),'F03/F04 exact')
    def test_pair_duplicate_capture_rejected(self):
        self.error(lambda q:q['receipts'][0]['settings'].__setitem__(1,q['receipts'][0]['settings'][0]),'duplicate capture ID')
    def test_pair_actual_setting_mismatch(self):
        self.error(lambda q:q['receipts'][0]['settings'][0].update(actual_render_distance=17),'requested/actual render settings invalid')
    def test_unsupported_build_and_distance(self):
        self.error(lambda q:q['receipts'][0]['scope'].update(build_id='fake-build'),'Invalid native identity')
        self.error(lambda q:q['receipts'][0]['settings'][0].update(actual_render_distance=33,requested_render_distance=33),'requested/actual render settings invalid')
    def test_reused_media_bytes_rejected(self):
        def mutate(q):
            x,y=q['receipts'][0]['settings']
            y['frame_media']=self.raw('copied-media',(self.root/x['frame_media']['path']).read_bytes(),'.mp4')
        self.error(mutate,'duplicate frame media bytes')
    def test_fake_media_and_traversal_rejected(self):
        def bad(q):
            x=q['receipts'][0]['settings'][0]
            x['frame_media']=self.raw('fake-media',b'\x00\x00\x00\x18ftypisom'+b'not video','.mp4')
            d=json.loads((self.root/x['frame_log']['path']).read_bytes())
            d['media_sha256']=x['frame_media']['sha256'];x['frame_log']=self.doc('fake-log',d)
        self.error(bad,'Native candidate media frame probe failed')
        self.error(lambda q:q['receipts'][0]['settings'][0]['frame_media'].update(path='../private.bin'),'unsafe evidence path')
    def test_frame_hash_tamper_rejected(self):
        def mutate(q):
            f=q['receipts'][0]['settings'][0];log=json.loads((self.root/f['frame_log']['path']).read_bytes())
            log['frames'][1]['frame_sha256']='0'*64;f['frame_log']=self.doc('bad-frame-hash',log)
        self.error(mutate,'decoded native frame metadata/hash mismatch')
    def test_load_hash_tamper_rejected(self):
        def mutate(q):
            x=q['receipts'][0]['settings'][0];d=json.loads((self.root/x['load_after']['path']).read_bytes());d['chunk_set_sha256']='0'*64;x['load_after']=self.doc('bad-load',d)
        self.error(mutate,'load set hash mismatch')
    def test_unstable_load_rejected(self):
        def mutate(q):
            x=q['receipts'][0]['settings'][0];d=json.loads((self.root/x['load_after']['path']).read_bytes());d['loaded_chunks'].append([100,100]);d['chunk_set_sha256']=V.object_sha(sorted(d['loaded_chunks']));x['load_after']=self.doc('bad-load',d)
        self.error(mutate,'load set did not remain stable')
    def test_raw_geometry_hash_counts_and_stage_rejected(self):
        for key,val,needle in [('stage','base_column_diagnostic','not final loaded native geometry'),('state_id_counts',{'0':8},'raw geometry tally mismatch'),('chunk_set_sha256','0'*64,'geometry/load snapshot identity mismatch')]:
            def mutate(q):
                x=q['receipts'][1]['region'];d=json.loads((self.root/x['region_receipt']['path']).read_bytes());d[key]=val;x['region_receipt']=self.doc('bad-geometry',d)
            self.error(mutate,needle)
    def test_fresh_control_must_be_independent_flag_off(self):
        self.error(lambda q:q['receipts'][1]['fresh_control']['scope'].update(world_session_id='fake-debug-session'),'fresh flag-off control')
        self.error(lambda q:q['receipts'][1]['fresh_control']['scope'].update(debug_flag=True),'fresh flag-off control')
    def test_transverse_axis_rejected(self):self.error(lambda q:q['receipts'][3].update(anchor=[32,64,1]),'same-axis/transverse')
    def test_reappearance_same_axis_and_farther(self):self.error(lambda q:q['receipts'][3]['reappearance'].update(anchor=[16,64,0]),'same-axis/transverse')
    def test_unsupported_scope_claim_reject(self):self.error(lambda q:q.update(claim_scope='universal_farlands_end'),'Wrong strict schema')
if __name__=='__main__':unittest.main(verbosity=2)
