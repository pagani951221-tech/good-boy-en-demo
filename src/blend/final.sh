# all finished pictures, one after the other (about half an hour):  sh src/blend/final.sh
cd "$(dirname "$0")"; export FULL=
[ -f build/f-done-s ] || true
sh go.sh 0 .0061 "before A 100 112 build/f-before.png" "combed A 100 112 build/f-combed.png" "wet A 100 112 build/f-wet.png" "suds A 100 128 build/f-suds.png" "blown W 100 112 build/f-blown.png"
sh go.sh 340 .0061 "trimmed A 100 112 build/f-trimmed.png" "done B 100 112 build/f-done.png" "short B 100 112 build/f-short.png" "long B 100 112 build/f-long.png"
FULL=1 sh go.sh 200 .0080 "done F 100 128 build/f-whole.png"
R="C:/Users/User/Desktop/高單價國外十家/_shared/3d/room.py"
for t in brush comb shower dryer scA scB tuft; do python "$R" "C:/Users/User/Desktop/blender-5.2.6/blender-5.2.6-windows-x64/blender.exe" -b -P tools.py -- 100 128 build $t 2>&1 | grep -E "Error|Traceback|line [0-9]|render s|memory" | grep -v HIP; done
python "$R" python lid.py; python "$R" python coat.py 340 shut; sh go.sh 0 .0061 "trimmed X 100 144 build/f-shut.png" "before X 100 144 build/f-shut-b.png"      # the closed eyes, with hair of their own
echo finished
