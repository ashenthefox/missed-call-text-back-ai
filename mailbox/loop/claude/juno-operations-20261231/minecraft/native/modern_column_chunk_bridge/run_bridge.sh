#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
JDK=../jdk25_local/jdk-25.0.5.1+2/bin
CP=$(find ../official_server_cp -name '*.jar' | sort | paste -sd:)
DEST="${1:?fresh output directory}"
ORDER="${2:-forward}"
mkdir "$DEST"
mkdir "$DEST/classes"
"$JDK/javac" -cp "$CP" -d "$DEST/classes" ModernChunkBridge.java
for cond in debug_control farlands_debug; do
 flags=(-DMC_DEBUG_ENABLED)
 if [ "$cond" = farlands_debug ]; then flags+=(-DMC_DEBUG_ENABLE_FARLANDS);fi
 "$JDK/java" -Xmx768m -XX:ActiveProcessorCount=2 "${flags[@]}" -cp "$DEST/classes:$CP" ModernChunkBridge "$cond" "$DEST/$cond" "$ORDER" >"$DEST/$cond.log" 2>&1
done
