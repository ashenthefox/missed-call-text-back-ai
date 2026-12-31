#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
# Exact authorized local official jars and JDK paths required; no downloads or game/server startup.
CP=$(find ../official_server_cp -name '*.jar' | sort | paste -sd:)
J=../jdk25_local/jdk-25.0.5.1+2/bin
mkdir replay_classes
"$J/javac" -cp "$CP" -d replay_classes *.java
for phase in on off; do
  option=()
  if [ "$phase" = on ]; then option=("-DMC_DEBUG_ENABLE_FARLANDS"); mode=farlands_debug; else mode=debug_control; fi
  "$J/java" -Xmx768m -XX:ActiveProcessorCount=2 -DMC_DEBUG_ENABLED "${option[@]}" -cp "replay_classes:$CP" AxisStageProbe "$mode" "replay_$phase" reverse >"replay_$phase.log" 2>&1
  diff -qr "$phase" "replay_$phase"
done
