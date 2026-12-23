# run scene N for S seconds; print chat the player saw
cd /home/claude/myth; n=$(wc -l < srv/me.log); echo "T0=Date.now()" > srv/mein; echo "b.chat('/trigger director set $1')" > srv/mein; sleep $2; tail -n +$((n+1)) srv/me.log | cut -c1-220
