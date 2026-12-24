#!/bin/bash
# b.sh 脚本 参数…：排队用显卡，和 lib/r.sh 同一把锁
L=/tmp/another-you.lock; until mkdir "$L" 2>/dev/null; do P=$(cat "$L/pid" 2>/dev/null); [ -n "$P" ] && ! kill -0 "$P" 2>/dev/null && rm -rf "$L"; sleep 1; done
echo $$ > "$L/pid"; trap 'rm -rf "$L"' EXIT; cd "$(dirname "$0")"; S=$1; shift; nice -n 5 /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P "$S" -- "$@" < /dev/null 2>&1 | grep -E "TIME|Error|error|Traceback|File|line|LOG"
