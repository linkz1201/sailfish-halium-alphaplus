#!/bin/bash
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
WORK="${KSU_WORK:-/tmp/ksu-boot-work}"
OUT_IMG="${OUT_IMG:-$ROOT/ci-out/boot-ksu-next.img}"
BASE_BOOT="${BASE_BOOT:-$ROOT/kernel-adaptation-halium-alphaplus/prebuilt/partitions/boot.img}"
KERNEL_REPO="${KERNEL_REPO:-https://gitlab.com/linkz-group/Linkz-project.git}"
KERNEL_BRANCH="${KERNEL_BRANCH:-halium-13.0-ksu}"

mkdir -p "$WORK" "$(dirname "$OUT_IMG")"

echo "=== 1. Fetching KernelSU-Next kernel source ($KERNEL_BRANCH) ==="
if [ ! -d "$WORK/kernel/.git" ]; then
    git clone --depth=1 -b "$KERNEL_BRANCH" "$KERNEL_REPO" "$WORK/kernel"
fi

echo "=== 2. Fetching toolchains (clang-r450784e, gcc-4.9, mkbootimg, avb, dtc) ==="
if [ ! -d "$WORK/clang/clang-r450784e" ]; then
    git clone --depth=1 --filter=blob:none --sparse -b master-kernel-build-2022         https://android.googlesource.com/platform/prebuilts/clang/host/linux-x86 "$WORK/clang"
    git -C "$WORK/clang" sparse-checkout set clang-r450784e
fi
[ -d "$WORK/gcc64" ] || git clone --depth=1 -b pie-gsi https://android.googlesource.com/platform/prebuilts/gcc/linux-x86/aarch64/aarch64-linux-android-4.9 "$WORK/gcc64"
[ -d "$WORK/gcc32" ] || git clone --depth=1 -b pie-gsi https://android.googlesource.com/platform/prebuilts/gcc/linux-x86/arm/arm-linux-androideabi-4.9 "$WORK/gcc32"
[ -d "$WORK/mkbootimg" ] || git clone --depth=1 https://android.googlesource.com/platform/system/tools/mkbootimg "$WORK/mkbootimg"
[ -d "$WORK/avb" ] || git clone --depth=1 -b android13-gsi https://android.googlesource.com/platform/external/avb "$WORK/avb"
if [ ! -x "$WORK/dtc_ext" ]; then
    curl -sSL --fail -o "$WORK/dtc_ext" https://github.com/LineageOS/android_prebuilts_misc/raw/lineage-15.1/linux-x86/dtc/dtc
    chmod +x "$WORK/dtc_ext"
fi

export PATH="$WORK/clang/clang-r450784e/bin:$WORK/gcc64/bin:$WORK/gcc32/bin:$PATH"
export ARCH=arm64
export CLANG_TRIPLE=aarch64-linux-gnu-
export CROSS_COMPILE=aarch64-linux-android-
export CROSS_COMPILE_ARM32=arm-linux-androideabi-
export DTC_EXT="$WORK/dtc_ext"

echo "=== 3. Compiling Image.gz with KernelSU-Next ==="
mkdir -p "$WORK/out"
make -C "$WORK/kernel" O="$WORK/out" CC=clang alphaplus_defconfig halium.config
make -C "$WORK/kernel" O="$WORK/out" CC=clang -j"$(nproc --all)" Image.gz

echo "=== 4. Repacking boot-ksu-next.img from prebuilt ramdisk/dtb ==="
python3 - "$BASE_BOOT" "$WORK" <<PY
import struct, pathlib, sys
boot = pathlib.Path(sys.argv[1]).read_bytes()
work = pathlib.Path(sys.argv[2])
magic, ksize, kaddr, rsize, raddr, ssize, saddr, taddr, psize, hdr_ver, os_ver = struct.unpack("<8s10I", boot[:48])
cmdline = boot[64:576].split(b"\x00", 1)[0].decode("ascii", "ignore")
extra_cmdline = boot[576:1600].split(b"\x00", 1)[0].decode("ascii", "ignore")
dtb_size = struct.unpack("<I", boot[1648:1652])[0]
def align(x): return ((x + psize - 1) // psize) * psize

k_off = psize
r_off = k_off + align(ksize)
s_off = r_off + align(rsize)
d_off = s_off + align(ssize)

(work / "ramdisk.img").write_bytes(boot[r_off:r_off+rsize])
(work / "dtb.img").write_bytes(boot[d_off:d_off+dtb_size])
(work / "cmdline.txt").write_text((cmdline + " " + extra_cmdline).strip())
PY

python3 "$WORK/mkbootimg/mkbootimg.py"     --kernel "$WORK/out/arch/arm64/boot/Image.gz"     --ramdisk "$WORK/ramdisk.img"     --dtb "$WORK/dtb.img"     --cmdline "$(cat "$WORK/cmdline.txt")"     --header_version 2     --base 0x00000000     --kernel_offset 0x00008000     --ramdisk_offset 0x01000000     --second_offset 0x00000000     --tags_offset 0x00000100     --dtb_offset 0x01f00000     --pagesize 4096     --os_version 13.0.0     --os_patch_level 2024-12     -o "$OUT_IMG"

AVBTOOL="$WORK/avb/avbtool.py"
[ -x "$WORK/avb/avbtool" ] && AVBTOOL="$WORK/avb/avbtool"
python3 "$AVBTOOL" add_hash_footer --image "$OUT_IMG" --partition_name boot --partition_size 100663296
ls -lh "$OUT_IMG"
