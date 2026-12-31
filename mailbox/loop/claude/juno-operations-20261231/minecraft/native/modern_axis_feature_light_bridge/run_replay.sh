#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
CP=$(find ../official_server_cp -name '*.jar' | sort | paste -sd:)
J=../jdk25_local/jdk-25.0.5.1+2/bin
mkdir replay_classes
"$J/javac" -cp "$CP" -d replay_classes ModernNativeFeatureLightRegionProbe.java
for phase in on off; do
 option=()
 if [ "$phase" = on ]; then option=("-DMC_DEBUG_ENABLE_FARLANDS"); fi
 "$J/java" -Xmx768m -XX:ActiveProcessorCount=2 -DMC_DEBUG_ENABLED "${option[@]}" -cp "replay_classes:$CP" ModernNativeFeatureLightRegionProbe "replay_$phase" 2 17 overworld 0 0 -123456789 overworld 2800000 -2800000 87654321 overworld -2900000 2900000 -98765 overworld 2850000 0 >"replay_$phase.log" 2>&1
done
