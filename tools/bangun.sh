#!/usr/bin/env bash
# Bangun ulang seluruh rumah: tekstur -> model -> cahaya -> aset web -> GLB.
# Jalankan dari mana saja: bash tools/bangun.sh [sampel_akhir] [sampel_awal]
set -euo pipefail
cd "$(dirname "$0")/.."
SPP=${1:-700}; LOW=${2:-64}; EMBREE=${EMBREE:-$PWD/work/embree}
mkdir -p work
[ -d work/venv ] || python3 -m venv work/venv
. work/venv/bin/activate
pip install -q numpy scipy opencv-python-headless
if [ ! -f "$EMBREE/include/embree4/rtcore.h" ]; then      # pustaka ray tracing Intel (Apache 2.0)
  mkdir -p "$EMBREE"
  curl -fsSL https://github.com/RenderKit/embree/releases/download/v4.4.0/embree-4.4.0.x86_64.linux.tar.gz | tar xz -C "$EMBREE"
fi
gcc -O3 -march=native -ffast-math -fno-finite-math-only -I"$EMBREE/include" -o work/bake tools/bake.c -L"$EMBREE/lib" -lembree4 -lm -lpthread -Wl,-rpath,"$EMBREE/lib"
[ -d tools/node/node_modules ] || (cd tools/node && npm install --silent)
python tools/textures.py work/tex
python tools/build.py
python tools/bake.py "$SPP" "$LOW"
python tools/packlight.py
python tools/webdump.py
node tools/node/pack.mjs "$PWD"
python tools/daftar.py
python tools/export_glb.py
echo "Selesai. Coba: python3 -m http.server 8000"
