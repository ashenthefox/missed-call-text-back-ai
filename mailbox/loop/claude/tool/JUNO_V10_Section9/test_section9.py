import unittest,tempfile,os,sys,json,subprocess
from pathlib import Path
from unittest.mock import patch
import JUNO_V10 as j
class Tests(unittest.TestCase):
    def setUp(self):
        t=tempfile.TemporaryDirectory(prefix='Juno kiểm tra & ');self.addCleanup(t.cleanup)
        d=Path(t.name);r=d/'root';x=r/'shorts'/'shorts_export'
        (x/'mc').mkdir(parents=True);(x/'scripts').mkdir()
        self.enterContext(patch.multiple(j,JUNO=d,ROOT=r,W=r,X=x,LOG=r/'log',require_read=lambda *a:None,check_storage=lambda *a:None,log=lambda *a:None))
    def cmd(self,s):return j.command_execute(j.parse_command(s),{'ready':True})
    def test_1_environment(self):
        env={'GATE_DUR_MIN':'90','gAtE_WoRdS':'0-1','FOX_CHECK_ONLY':'1','NOFADE':'0','PATH':'keep'}
        for a in j.SHORTS:
            v=j.lane_env(a,env)
            self.assertEqual([v[k] for k in 'GATE_LEN GATE_MIN_DUR GATE_DUR_MIN GATE_DUR_MAX NOFADE GATE_V9 STEP'.split()],['24','20','20','25','1','1','1'])
            self.assertEqual(v.get('GATE_HOOK'),'5-8' if a=='shoebilly' else None)
            self.assertNotIn('FOX_CHECK_ONLY',v)
        for a in ('edit','minecraft'):self.assertEqual(j.lane_env(a,env),{'PATH':'keep'})
    def test_2_review(self):
        self.cmd('new shoebilly obj')
        x=j.X;d=j.jobdir('obj');vo=x/'obj_vo'
        for p in [x/'mc/obj_script.py',x/'scripts/short_obj.py']:p.write_text('pass')
        j.record_pair(dict(j.source_hashes('obj'),reviewed=True))
        calls=[]
        def engine(a,env,**kwargs):
            calls.append(a[3])
            if a[3]=='voice':
                vo.mkdir()
                for n in ['vo.wav','timings.json','words.json']:(vo/n).write_bytes(b'x')
            if a[3]=='plan':j.record(j.planned('shoebilly','obj'),{'shots':{'a':[1,9],'b':[10,18]}})
            if a[3]=='stills':
                self.assertEqual(a[4:],['5','14']);(x/'obj_st').mkdir()
                for i in a[4:]:(x/'obj_st'/(i+'.png')).write_bytes(b'x')
                (x/'obj_sheet.jpg').write_bytes(b'y')
        with patch.object(j,'run_owner',engine),patch.object(j,'full_short') as render,patch.object(j,'final_sheet') as sheet:
            with self.assertRaises(RuntimeError):self.cmd('shoebilly full obj')
            self.cmd('shoebilly stills obj');self.cmd('shoebilly stills obj')
            self.assertEqual(calls,['gate','lines','voice','words','plan','stills','stills'])
            token=j.readrec(d/'review-request.json')['digest']
            with self.assertRaises(RuntimeError):self.cmd('shoebilly full obj')
            with self.assertRaises(RuntimeError):self.cmd('shoebilly approve obj '+token+' ""')
            self.cmd('shoebilly approve obj '+token+' "Checked framing with captions hidden and read every visual joke"')
            for p in [vo/'vo.wav',vo/'words.json',x/'obj_sheet.jpg',x/'obj_st/5.png',x/'out/sobj_meta.json',x/'mc/obj_script.py']:
                b=p.read_bytes();p.write_bytes(b+b'x')
                with self.assertRaises(Exception):self.cmd('shoebilly full obj')
                p.write_bytes(b)
            render.assert_not_called();self.cmd('shoebilly full obj');render.assert_called_once();sheet.assert_called_once()
    def test_3_fox(self):
        d=j.create_job('ashen','a')
        with self.assertRaises(RuntimeError):self.cmd('ashen full a')
        with patch.object(j,'run') as run:
            j.fox_run('a',{'STEP':'3','FOX_CHECK_ONLY':'1'})
            args,env=run.call_args.args
            self.assertEqual(args[3:],['720','1280','4','-']);self.assertEqual(env['STEP'],'1')
            self.assertNotIn('FOX_CHECK_ONLY',env)
            self.assertEqual(env['FOX_PLAN'],str(d/'plan.json'))
    def test_4_jobs(self):
        for lane in j.LANES:self.cmd('new '+lane+' '+lane)
        self.assertTrue((j.jobdir('edit')/'Music').is_dir())
        for s in ['new edit EDIT','new minecraft ../out','new ashen nul','new edit a/b','minecraft film-job ../../f','minecraft register x']:
            with self.assertRaises(Exception):self.cmd(s)
    def test_4_trust(self):
        d=j.create_job('minecraft','m')
        a,b=j.scripts('minecraft','m')
        for p in (a,b):p.write_text('pass')
        token=j.script_id('minecraft','m')
        a.write_text('print(123)')
        with self.assertRaises(RuntimeError):j.register_local('minecraft','m',token)
        j.register_local('minecraft','m',j.script_id('minecraft','m'))
        with patch.object(j,'run_owner') as run,patch.object(j,'final_sheet') as sheet:
            self.cmd('minecraft film-job m')
            self.assertEqual(Path(run.call_args.args[0][2]).read_bytes(),a.read_bytes())
            with patch.object(j,'native_cut') as cut:self.cmd('minecraft cut-job m');cut.assert_called_once();sheet.assert_called_once()
            b.write_text('print(345)')
            with self.assertRaises(RuntimeError):self.cmd('minecraft film-job m')
            self.assertEqual(run.call_count,1)
    @unittest.skipIf(os.name=='nt','POSIX symlink fixture')
    def test_4_links(self):
        d=j.create_job('minecraft','test')
        (d/'source/film.py').symlink_to(Path(__file__).resolve())
        with self.assertRaises(RuntimeError):j.scripts('minecraft','test')
    def test_5_decode(self):
        p=j.ROOT/'sample.mp4';d=j.ROOT/'sheet'
        for length in [2,8]:
            subprocess.run(['ffmpeg','-v','error','-y','-f','lavfi','-i','testsrc2=size=160x90:rate=30','-t',str(length),str(p)],check=True)
            if length==2:
                with self.assertRaises(RuntimeError):j.sheet_worker(p,d)
                self.assertFalse(d.exists());continue
            j.sheet_worker(p,d);data=j.readrec(d/'frames.json')
            self.assertEqual(data['opening'],list(range(210)));self.assertEqual(data['ending'],list(range(180,240)))
            self.assertEqual(j.sha(p),data['video_sha256'])
    def test_5_edit(self):
        p=j.W/'edit_jobs/a/unstable_engine/out/edit.mp4';p.parent.mkdir(parents=True)
        with patch.object(j,'run_owner',lambda *a,**k:p.write_bytes(b'export')),patch.object(j,'final_sheet') as sheet:
            self.cmd('edit go a');self.cmd('edit fix a');sheet.assert_called_once()
    def test_6_native_only(self):
        if sys.platform!='win32':
            with self.assertRaisesRegex(RuntimeError,'Windows x64'):j.p0_matrix()
        else:self.skipTest('Use START_JUNO.cmd --p0 separately for live Windows proof')
if __name__=='__main__':unittest.main(verbosity=2)
