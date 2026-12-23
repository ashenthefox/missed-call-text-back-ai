cd /home/claude/mc; export DISPLAY=:7 LIBGL_ALWAYS_SOFTWARE=1 GALLIUM_DRIVER=llvmpipe MESA_GL_VERSION_OVERRIDE=4.5
pgrep -f "Xvfb :7" >/dev/null || (Xvfb :7 -screen 0 1280x720x24 +extension GLX >/dev/null 2>&1 &) ; sleep 1
CP=$(python3 -c "import json;print(':'.join(json.load(open('run.json'))['cp']))"); M=$(python3 -c "import json;d=json.load(open('run.json'));print(d['main'],d['ai'])"); set -- $M "$@"
cd game; exec java -Xmx3500M -XX:+UseG1GC -Dfabric.development=false -cp "$CP" $1 --username AshenTheFox --version 1.21.11 --gameDir /home/claude/mc/game --assetsDir /home/claude/mc/assets --assetIndex $2 --uuid 00000000-0000-0000-0000-000000000007 --accessToken 0 --userType legacy --width 1280 --height 720 ${QP:+--quickPlaySingleplayer "$QP"}
