# Every tool used, with links and exact role

| Step | Tool | Role | Link |
|---|---|---|---|
| 3D render | Blender via `bpy` 5.3.0 (pip wheel), Cycles CPU | headless scenes, 540x960, 4 spp | https://www.blender.org , https://pypi.org/project/bpy/ |
| Denoise | Intel Open Image Denoise (inside Blender, quality FAST, RGB input) | clean 4 spp frames | https://www.openimagedenoise.org |
| 3D assets | Poly Haven models, textures, HDRIs (CC0); API https://api.polyhaven.com (send a User-Agent header or you get 403) | hero object, walls, floors, sky | https://polyhaven.com , https://polyhaven.com/license |
| Voice | Chatterbox TTS 0.1.7 (MIT), CPU | narration, exaggeration 0.35, cfg 0.5, temperature 0.7, seed 7 | https://github.com/resemble-ai/chatterbox |
| Word timing | faster-whisper 1.2.1, model base.en, int8 CPU | per-line word times | https://github.com/SYSTRAN/faster-whisper |
| Video | ffmpeg 6 (`minterpolate`, `loudnorm`, `ebur128`, libx264, aac) | 30->60 fps, loudness, encode | https://ffmpeg.org |
| Imaging | Pillow + NumPy (system python) | zoom, bloom, captions, QA sheets | https://python-pillow.org , https://numpy.org |
| Captions font | Montserrat (OFL) | word-by-word captions | https://fonts.google.com/specimen/Montserrat |
| Hosting | any public HTTPS URL (I used a git branch + raw.githubusercontent.com) | the upload API fetches the mp4 from here | https://docs.github.com |
| Upload + schedule | a social posting API (I used the Zernio connector: `posts_create_post`, YouTube, Entertainment category 24, not made for kids). Alternative: YouTube Data API v3 `videos.insert` | publishing at the slot | https://developers.google.com/youtube/v3 |
| Research | web search with 2+ credible sources per number (Guinness, IEEE, official bodies, reputable news) | verified facts | n/a |
| Orchestration | `run_short.sh` (this kit); a scheduler that messages the same chat/session each day | daily cadence, max 1 post/day | n/a |

Optional (from the ChatGPT repo, NOT adopted): GitHub Actions orchestration, Sketchfab acquisition (licence risk; stay with CC0/CC-BY), Kokoro TTS fallback, its synthesized sound effects and loudness routine.

Not in the kit on purpose: any credentials. Keep API keys/tokens in environment variables on your machine.
