#!/bin/bash
set -e

export PATH="/mnt/wsl/halium/sailfish/sdks/sfossdk/usr/bin:$PATH"
TARGET="SailfishOS-latest-aarch64"
REPO="/mnt/wsl/halium/sailfish/local-repo"

cd "$HOME/g8-ims-bridge"
rm -rf RPMS
mb2 -t "$TARGET" build

mkdir -p "$REPO"
cp -v RPMS/*.rpm "$REPO/"
createrepo_c "$REPO"
