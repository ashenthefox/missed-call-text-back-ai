cd /home/claude/mc; export DISPLAY=:8 LIBGL_ALWAYS_SOFTWARE=1 GALLIUM_DRIVER=llvmpipe MESA_GL_VERSION_OVERRIDE=4.5
pgrep -f "Xvfb :8" >/dev/null || (Xvfb :8 -screen 0 1920x1080x24 +extension GLX >/dev/null 2>&1 &) ; sleep 1
CP=$(python3 -c "import json;print(':'.join(json.load(open('run.json'))['cp']))"); M=$(python3 -c "import json;d=json.load(open('run.json'));print(d['main'],d['ai'])"); set -- $M "$@"
cd /home/claude/film/game; exec java -Xmx3500M -XX:+UseG1GC -Dfabric.development=false -cp "$CP" $1 --username AshenTheFox --version 1.21.11 --gameDir /home/claude/film/game --assetsDir /home/claude/mc/assets --assetIndex $2 --uuid 00000000-0000-0000-0000-000000000007 --accessToken 0 --userType legacy --width ${W:-1920} --height ${H:-1080} ${QP:+--quickPlaySingleplayer "$QP"}
