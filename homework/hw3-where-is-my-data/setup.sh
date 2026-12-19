#!/usr/bin/env bash
# S3 Where is my data? Three annex repos (laptop, server, usb); usb is "unplugged"; one copy is corrupt.
# Usage: setup.sh <target-dir>      Creates <dir>/laptop  <dir>/server  <dir>/usb.UNPLUGGED
set -euo pipefail
T="${1:?usage: setup.sh <target-dir>}"
[ -e "$T" ] && { echo "$T exists; choose a new path"; exit 1; }
mkdir -p "$T" && cd "$T"
export GIT_AUTHOR_NAME=Bot GIT_AUTHOR_EMAIL=bot@example.com GIT_COMMITTER_NAME=Bot GIT_COMMITTER_EMAIL=bot@example.com
git init -q -b main laptop && cd laptop && git annex init "laptop" -q 2>/dev/null
mkdir reads
head -c 200000 /dev/urandom | base64 > reads/A_sample1.fastq      # will have 3 copies
head -c 200000 /dev/urandom | base64 > reads/B_sample2.fastq      # only on usb + laptop, then dropped from laptop
head -c 200000 /dev/urandom | base64 > reads/C_sample3.fastq      # only on laptop (1 copy!)
head -c 200000 /dev/urandom | base64 > reads/D_sample4.fastq      # laptop + server, but server copy gets corrupted
git annex add -q reads && git commit -qm "Add four read files"
cd .. && git clone -q laptop server && (cd server && git annex init "server" -q 2>/dev/null)
git clone -q laptop usb && (cd usb && git annex init "usb" -q 2>/dev/null)
cd laptop
git remote add server ../server; git remote add usb ../usb
git annex copy -q --to server reads/A_sample1.fastq reads/D_sample4.fastq
git annex copy -q --to usb reads/A_sample1.fastq reads/B_sample2.fastq
git annex sync --no-content -q >/dev/null 2>&1 || true
git annex drop -q --force reads/B_sample2.fastq 2>/dev/null || git annex drop -q reads/B_sample2.fastq
# corrupt the server copy of D
k=$(git annex lookupkey reads/D_sample4.fastq)
f=$(cd ../server && git annex contentlocation "$k")
chmod u+w "../server/$f" && echo "CORRUPTED" >> "../server/$f"
cd .. && mv usb usb.UNPLUGGED
echo "Ready. Work in $T/laptop. 'usb' is unplugged (folder renamed to usb.UNPLUGGED)."
