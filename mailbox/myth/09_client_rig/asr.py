import sys; from faster_whisper import WhisperModel
w=WhisperModel('base.en',device='cpu',compute_type='int8',cpu_threads=2)
for s in w.transcribe(__import__('soundfile').read(sys.argv[1],dtype='float32')[0],beam_size=3,vad_filter=False,condition_on_previous_text=False)[0]: print(round(s.start,1),round(s.end,1),s.text)
