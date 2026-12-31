#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
: "${SDK36:?Set SDK36 to the Android 36 platform directory}"
: "${BUILD36:?Set BUILD36 to Android build-tools 36.0.0}"
out=${OUT:-/workspace}
mkdir -p "$out"
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
jar="$SDK36/android.jar"
mkdir -p "$tmp"/{classes,assets,res/drawable-nodpi,base/{dex,manifest}}
cp ../{index.html,192.png,512.png,app.webmanifest} "$tmp/assets/"
cp -r ../ocr ../ai ../studio ../fonts "$tmp/assets/"
cp ../512.png "$tmp/res/drawable-nodpi/icon.png"
cp -r res/values "$tmp/res/"
"$BUILD36/aapt2" compile --dir "$tmp/res" -o "$tmp/res.zip"
if [[ -n "${ECJ:-}" ]];then
 java -jar "$ECJ" -8 -proc:none -classpath "$jar" -d "$tmp/classes" MainActivity.java ShareType.java ShareProvider.java PrintTransfer.java Feedback.java
else
 javac -source 8 -target 8 -encoding UTF-8 -classpath "$jar" -d "$tmp/classes" MainActivity.java ShareType.java ShareProvider.java PrintTransfer.java Feedback.java
fi
java -cp "$BUILD36/lib/d8.jar" com.android.tools.r8.D8 --min-api 26 --lib "$jar" --output "$tmp/base/dex" "$tmp"/classes/io/github/hparsian/chapyar/*.class
link(){ "$BUILD36/aapt2" link -I "$jar" -A "$tmp/assets" "$tmp/res.zip" --manifest "$1" -o "$2" "${@:3}"; }
apk(){
 link "$1" "$tmp/raw.apk"
 (cd "$tmp/base/dex";zip -q "$tmp/raw.apk" classes.dex)
 "$BUILD36/zipalign" -f -p 4 "$tmp/raw.apk" "$2"
}
python3 - "$tmp/assets/index.html" <<'PY'
import sys,pathlib
p=pathlib.Path(sys.argv[1])
s=p.read_text().replace('async function shareOutputFile(file,index){','async function shareOutputFile(file,index){if(device)return downloadFile(file,file.name,false,true);')
start=s.index('async function downloadFile(')
end=s.index('save.onclick=()=>outputDialog',start)
s=s[:start]+pathlib.Path('transfer.js').read_text()+s[end:]
import re,xml.etree.ElementTree as ET
version=ET.parse('AndroidManifest.xml').getroot().get('{http://schemas.android.com/apk/res/android}versionName')
label=version.translate(str.maketrans('0123456789.','۰۱۲۳۴۵۶۷۸۹٫'))
s,n=re.subn(r'(<header>.*?<small>)[^<]+(</small>)',lambda m:m[1]+label+m[2],s,count=1)
assert n==1
s=re.sub(r'چاپیار [۰-۹]+ • آزمون محلی','چاپیار '+label+' • آزمون محلی',s)
s=s.replace('<header>',"""<style>
#androidUpdate{background:#96efda;color:#102338;border:1px solid #96efda;min-height:44px;padding:6px 12px;font-size:14px;font-weight:700}
#androidUpdate:active{background:#68d5bc}
#androidUpdate:focus-visible{outline:2px solid white;outline-offset:3px}
</style><header>""",1)
s=s.replace('</header>','<button id="androidUpdate" onclick="ChapYarDevice.check()">به‌روزرسانی</button></header>',1)
assert 'device.share()' in s and 'shareNative=false' in s and 'ChapYarDevice.check()' in s
p.write_text(s)
PY
apk AndroidManifest.xml "$out/ChapYar-release-unsigned.apk"
java -jar "$BUILD36/lib/apksigner.jar" sign --ks "$KEYSTORE" --ks-pass "file:$PASSFILE" --out "$out/ChapYar.apk" "$out/ChapYar-release-unsigned.apk"
java -jar "$BUILD36/lib/apksigner.jar" verify --verbose "$out/ChapYar.apk"
