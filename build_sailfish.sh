#!/bin/bash
set -e
RELEASE="${RELEASE:-5.1.0.11}"
RELEASEMAJMIN="${RELEASEMAJMIN:-5.1}"
ARCH="${ARCH:-aarch64}"
DEVICE="${DEVICE:-halium-alphaplus}"

if ! command -v mb2 >/dev/null 2>&1 || ! command -v sb2 >/dev/null 2>&1 || ! command -v mic >/dev/null 2>&1; then
    echo "ERROR: Ejecuta este script dentro del Sailfish Platform SDK (sfossdk)."
    echo "Ejemplo dentro de sfossdk:"
    echo "  cd /parentroot$(pwd) && ./build_sailfish.sh"
    exit 1
fi

if [ -z "${TARGET:-}" ]; then
    if [ -d "/srv/mer/targets/SailfishOS-${RELEASE}-${ARCH}" ]; then
        TARGET="SailfishOS-${RELEASE}-${ARCH}"
    elif [ -d "/srv/mer/targets/SailfishOS-latest-${ARCH}" ]; then
        TARGET="SailfishOS-latest-${ARCH}"
    else
        TARGET="$(sb2-config -l 2>/dev/null | grep -E "^SailfishOS-.*-${ARCH}$" | grep -v "\.default$" | head -n 1 || true)"
        TARGET="${TARGET:-SailfishOS-latest-${ARCH}}"
    fi
fi

ROOT="$(cd "$(dirname "$0")" && pwd)"
BUILD_DIR="${BUILD_DIR:-$ROOT/_build}"
STAGE="$BUILD_DIR/stage"
REPO="$BUILD_DIR/local-repo"
OUT="$BUILD_DIR/out"
KS="$OUT/Jolla-@RELEASE@-halium-alphaplus-devel-@ARCH@.ks"
mkdir -p "$STAGE" "$REPO" "$OUT"

if ! command -v createrepo_c >/dev/null 2>&1; then
    sudo zypper --non-interactive --no-gpg-checks in createrepo_c || true
fi
createrepo_c "$REPO"

ensure_repos() {
    sb2 -t "$TARGET" -m sdk-install -R zypper --non-interactive rr adaptation-community adaptation-halium halium13 hw-common chum local-alphaplus 2>/dev/null || true
    sb2 -t "$TARGET" -m sdk-install -R zypper ar -f --no-gpgcheck "https://repo.sailfishos.org/obs/nemo:/devel:/hw:/halium:/13/sailfish_latest_${ARCH}/" halium13
    sb2 -t "$TARGET" -m sdk-install -R zypper ar -f --no-gpgcheck "https://repo.sailfishos.org/obs/nemo:/devel:/hw:/common/sailfish_latest_${ARCH}/" hw-common
    sb2 -t "$TARGET" -m sdk-install -R zypper ar -f --no-gpgcheck "https://repo.sailfishos.org/obs/sailfishos:/chum/${RELEASEMAJMIN}_${ARCH}/" chum
    sb2 -t "$TARGET" -m sdk-install -R zypper ar -f --no-gpgcheck "file://$REPO" local-alphaplus
    sb2 -t "$TARGET" -m sdk-install -R zypper --non-interactive --no-gpg-checks ref || true
}

strip_llvmpipe() {
    for mp in mesa-llvmpipe-libEGL mesa-llvmpipe-libEGL-devel mesa-llvmpipe-libGLESv2 mesa-llvmpipe-libGLESv2-devel; do
        sb2 -t "$TARGET" -m sdk-install -R rpm -q "$mp" >/dev/null 2>&1 && sb2 -t "$TARGET" -m sdk-install -R rpm -e --nodeps "$mp" || true
    done
}

echo "=== 0. Fixing chroot DNS & target repos ($TARGET) ==="
if [ ! -f /.dockerenv ]; then
    sudo sh -c "rm -f /etc/resolv.conf && printf \"nameserver 1.1.1.1\nnameserver 8.8.8.8\n\" > /etc/resolv.conf" || true
fi
sudo rm -f "/srv/mer/targets/$TARGET/var/run/zypp.pid" || true
ensure_repos

echo "=== 1. Installing target build dependencies ==="
# community-adaptation-devel runs ssu-update-repos in %post which resets target repos
sb2 -t "$TARGET" -m sdk-install -R zypper --non-interactive --no-gpg-checks in --force-resolution community-adaptation-devel
ensure_repos
strip_llvmpipe

# Install Halium/libhybris core deps before Qt5 so mesa-llvmpipe is not pulled in
sb2 -t "$TARGET" -m sdk-install -R zypper --non-interactive --no-gpg-checks in --force-resolution \
    android-headers droid-config-halium \
    libhybris libhybris-libEGL libhybris-libGLESv2 \
    libhybris-devel libhybris-libhardware-devel \
    qt5-qpa-hwcomposer-plugin mce-plugin-libhybris hybris-libsensorfw-qt5-binder

DEPS=(
    qt5-qttools-kmap2qmap qtscenegraph-adaptation
    pulseaudio-devel ccache libtool-ltdl-devel meson "pkgconfig(alsa)" "pkgconfig(libudev)"
    libgbinder-devel libglibutil-devel glib2-devel dbus-devel ngfd-plugin-devel
)
for pkg in "${DEPS[@]}"; do
    sb2 -t "$TARGET" -m sdk-install -R zypper --non-interactive --no-gpg-checks in --force-resolution "$pkg"
done
strip_llvmpipe

if ! sb2 -t "$TARGET" -m sdk-install -R zypper --non-interactive --no-gpg-checks in --force-resolution libtls-padding; then
    echo "=== 1b. Building libtls-padding from UBports source (missing from OBS) ==="
    rm -rf "$STAGE/libtls-padding"
    git clone --depth=1 https://gitlab.com/ubports/core/hybris-support/tls-padding.git "$STAGE/libtls-padding"
    mkdir -p "$STAGE/libtls-padding/rpm"
    cat <<SPEC > "$STAGE/libtls-padding/rpm/libtls-padding.spec"
Name:           libtls-padding
Version:        1.0.0
Release:        1
Summary:        Reserve some TLS spaces
License:        BSD-3-Clause
BuildRequires:  gcc-c++

%description
Doesn't do anything but reserve some TLS spaces for libhybris/bionic.

%build
g++ -O2 -fPIC -shared tls-padding.cpp -o libtls-padding.so

%install
rm -rf %{buildroot}
mkdir -p %{buildroot}%{_libdir}
install -m 0755 libtls-padding.so %{buildroot}%{_libdir}/libtls-padding.so

%files
%{_libdir}/libtls-padding.so
SPEC
    (
        cd "$STAGE/libtls-padding"
        git add -A
        git -c user.name="Builder" -c user.email="builder@localhost" commit -qm "add rpm spec"
        mb2 -t "$TARGET" build --no-check
        cp -v RPMS/*.rpm "$REPO/"
        sb2 -t "$TARGET" -m sdk-install -R rpm -Uvh --force --nodeps RPMS/*.rpm
    )
fi

stage_pkg() {
    pkg="$1"
    rm -rf "$STAGE/$pkg"
    cp -a "$ROOT/$pkg" "$STAGE/$pkg"
    rm -rf "$STAGE/$pkg/RPMS" "$STAGE/$pkg/tmp" "$STAGE/$pkg/documentation.list" "$STAGE/$pkg/.git" "$STAGE/$pkg/.mb2"
    git -C "$STAGE/$pkg" init -q
    git -C "$STAGE/$pkg" add -A
    git -C "$STAGE/$pkg" -c user.name="Builder" -c user.email="builder@localhost" commit -qm "build"
}

echo "=== 2. Building kernel-adaptation-halium-alphaplus ==="
stage_pkg kernel-adaptation-halium-alphaplus
(
    cd "$STAGE/kernel-adaptation-halium-alphaplus"
    mb2 -t "$TARGET" build --no-check
    cp -v RPMS/*.rpm "$REPO/"
    sb2 -t "$TARGET" -m sdk-install -R rpm -Uvh --force --nodeps RPMS/*.rpm
)

echo "=== 3. Building droid-config-halium-alphaplus ==="
stage_pkg droid-config-halium-alphaplus
(
    cd "$STAGE/droid-config-halium-alphaplus"
    mb2 -t "$TARGET" build --no-check
    cp -v RPMS/*.rpm "$REPO/"
    sb2 -t "$TARGET" -m sdk-install -R rpm -Uvh --force --nodeps RPMS/droid-config-halium-alphaplus-*.rpm
    ensure_repos
)

echo "=== 3b. Building ngfd-plugin-vibrator-aidl ==="
stage_pkg ngfd-plugin-vibrator-aidl
(
    cd "$STAGE/ngfd-plugin-vibrator-aidl"
    mb2 -t "$TARGET" build --no-check
    cp -v RPMS/*.rpm "$REPO/"
)

echo "=== 4. Building pulseaudio-modules-droid (Sailfish $RELEASE ABI) ==="
if [ ! -d "$STAGE/pulseaudio-modules-droid/.git" ]; then
    rm -rf "$STAGE/pulseaudio-modules-droid"
    git clone --recursive https://github.com/mer-hybris/pulseaudio-modules-droid.git "$STAGE/pulseaudio-modules-droid"
fi
(
    cd "$STAGE/pulseaudio-modules-droid"
    rm -rf RPMS
    mb2 -t "$TARGET" build --no-check
    cp -v RPMS/*.rpm "$REPO/"
    sb2 -t "$TARGET" -m sdk-install -R rpm -Uvh --force --nodeps RPMS/*.rpm
)

echo "=== 5. Building pulseaudio-modules-droid-hidl ==="
if [ ! -d "$STAGE/pulseaudio-modules-droid-hidl/.git" ]; then
    rm -rf "$STAGE/pulseaudio-modules-droid-hidl"
    git clone https://github.com/mer-hybris/pulseaudio-modules-droid-hidl.git "$STAGE/pulseaudio-modules-droid-hidl"
fi
(
    cd "$STAGE/pulseaudio-modules-droid-hidl"
    sed -i "s/^Release:.*/Release: 99/" rpm/*.spec
    git add -A && (git diff --cached --quiet || git -c user.name="Builder" -c user.email="builder@localhost" commit -qm "bump release to 99")
    rm -rf RPMS
    mb2 -t "$TARGET" build --no-check
    cp -v RPMS/*.rpm "$REPO/"
)

echo "=== 6. Building droid-hal-version-halium-alphaplus ==="
strip_llvmpipe
stage_pkg droid-hal-version-halium-alphaplus
(
    cd "$STAGE/droid-hal-version-halium-alphaplus"
    mb2 -t "$TARGET" build --no-check
    cp -v RPMS/*.rpm "$REPO/"
)

echo "=== 7. Updating local RPM repository metadata ==="
createrepo_c "$REPO"
sb2 -t "$TARGET" -m sdk-install -R zypper --non-interactive --no-gpg-checks ref local-alphaplus || true

if [ "${SKIP_MIC:-0}" = "1" ]; then
    echo "=== 8. Skipping mic image build (SKIP_MIC=1) ==="
    exit 0
fi

echo "=== 8. Building Sailfish OS image with mic ==="
sudo rm -rf "$OUT/sfe-$DEVICE-$RELEASE"
cp -v "$ROOT/droid-config-halium-alphaplus/sparse/usr/share/kickstarts/Jolla-@RELEASE@-halium-alphaplus-devel-@ARCH@.ks" "$KS"
sed -i -e "s|file:///parentroot/mnt/wsl/halium/sailfish/local-repo/|file://$REPO/|g" -e "s|http://repo.sailfishos.org/|https://repo.sailfishos.org/|g" "$KS"
sudo mic create loop --arch="$ARCH"     --tokenmap="ARCH:$ARCH,RELEASE:$RELEASE,RELEASEMAJMIN:$RELEASEMAJMIN,EXTRA_NAME:-test1,DEVICEMODEL:$DEVICE"     --record-pkgs=name,url     --outdir="$OUT/sfe-$DEVICE-$RELEASE"     "$KS"
echo "=== DONE ==="
ls -lh "$OUT/sfe-$DEVICE-$RELEASE"
