# sh go.sh <hairs per cm2, 0 = keep the coats> <radius> "<shot arguments>" ...    grows the coats, then one picture after the other, each step in its own place in the queue
cd "$(dirname "$0")"; R="C:/Users/User/Desktop/高單價國外十家/_shared/3d/room.py"; mkdir -p build
if [ "$1" != 0 ]; then st=""; for a in "$@"; do case "$a" in [a-z]*) st="$st ${a%% *}";; esac; done; python "$R" python coat.py $1 $(echo $st | tr ' ' '\n' | sed 's,foam,wet,;s,suds,wet,' | sort -u); fi; export RAD=$2; shift 2
for a in "$@"; do python "$R" "C:/Users/User/Desktop/blender-5.2.6/blender-5.2.6-windows-x64/blender.exe" -b -P shot.py -- $a 2>&1 | grep -E "Error|Traceback|line [0-9]|render s|not found|memory" | grep -v HIP; done
