#!/usr/bin/env bash
# Run from the repository root with bash build-v412.sh
set -euo pipefail
cd "$(dirname "$0")"
if [[ -e site ]]; then echo 'site already exists. Use a clean checkout.' >&2; exit 1; fi
archive=$(mktemp)
trap 'rm -f "$archive"' EXIT
cat release-parts/part-*.b64 | base64 --decode > "$archive"
echo 'add5abfbef0df621a104a83f2bf79235c0e5bf3bfd0004e292755a99e938e77e'"  $archive" | sha256sum -c -
mkdir site
unzip -q "$archive" index.html manifest.json sw.js 'icons/*' -d site
python3 patches/pwa2.py site
echo 'c1fd355a12547a0960ba527018d178c3e5d64d1ea90c7ff930123dd444f9e625  site/index.html' | sha256sum -c -
echo '23f8a16fda2f3683e57efa0b17d8f73b4eddb1f3c084977cd1e2dcd87995c672  site/sw.js' | sha256sum -c -
python3 patches/pwa3.py site
echo 'da629cbda75ac3e5edec517942195318940b52cdb818a2de38994f959d43b626  site/index.html' | sha256sum -c -
echo '7da5a1b860910da62958310180278973abe543b5b7dd943964029ee72406f3bb  site/sw.js' | sha256sum -c -
python3 patches/pwa4.py site
echo 'bc6e4da22755e3d65c5edde2fc7d1ab650e8b066e2ef95af08c947705f950019  site/index.html' | sha256sum -c -
echo '3bb6e75b7aa148a6acdd4a501d491965dd1345c28a4569d3965fa5db3b9a29b9  site/sw.js' | sha256sum -c -
python3 patches/pwa5.py site
echo '58ff90a3195259f9c8a50bcbc3efbd3813ee2ddaa1235890c7dcc0dd19caba08  site/index.html' | sha256sum -c -
echo '27873b879f66995ed6eaa9ae28788de1bd7fe9909f4c0f16200e0c26c6c6e4d7  site/sw.js' | sha256sum -c -
git apply --directory=site --whitespace=nowarn patches/v49.patch
echo 'b198e2ef42b9dc5903b07485fd23f5a410f696587800bd90695481b8a29aba8f  site/index.html' | sha256sum -c -
git apply --directory=site --whitespace=nowarn patches/v410.patch
echo '4e63f5af5835bc68848ae286a0ae82ad657576f9752ff7901b4416ed9d40faff  site/index.html' | sha256sum -c -
git apply --directory=site --whitespace=nowarn patches/v411.patch
echo 'd77b29c01a283efd2d6466c7877cbf860cce511f2dd1e19154fc71628a78c83b  site/index.html' | sha256sum -c -
git apply --directory=site --whitespace=nowarn patches/v412.patch
sed -i "s/^const VERSION = '4.4-PWA.5';/const VERSION = '4.12';/" site/sw.js
echo '5dd4a36d55147a56ad449a62d77536602194687b26cef37bde900179e84c54e7  site/index.html' | sha256sum -c -
echo '1b6e4807400160c1ef7dee38aa2a78346842826d7d8f99ff5c4c3a9ed9e53525  site/sw.js' | sha256sum -c -
touch site/.nojekyll
