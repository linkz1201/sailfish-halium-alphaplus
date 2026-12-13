#!/usr/bin/env python3
import os
import shutil
import subprocess
from pathlib import Path

WORK = Path("/mnt/wsl/halium/sailfish/work")
UT_TAR = Path("/mnt/wsl/halium/device_alphaplus/out/device_alphaplus_usrmerge.tar.xz")
UT_OVERLAY = Path("/mnt/wsl/halium/device_alphaplus/overlay/system")
ALGIZ = WORK / "droid-config-halium-algiz"
SIMPLIFIED = WORK / "kernel-adaptation-simplified"


def write(path: Path, text: str, mode: int = 0o644) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text.lstrip("\n"), encoding="utf-8")
    os.chmod(path, mode)


def setup_kernel_pkg() -> None:
    kdir = WORK / "kernel-adaptation-halium-alphaplus"
    if kdir.exists():
        shutil.rmtree(kdir)
    (kdir / "prebuilt").mkdir(parents=True)
    (kdir / "udev").mkdir(parents=True)

    subprocess.run(
        [
            "tar",
            "-xf",
            str(UT_TAR),
            "-C",
            str(kdir / "prebuilt"),
            "partitions/boot.img",
            "system/usr/lib/modules",
        ],
        check=True,
    )

    shutil.copy2(
        SIMPLIFIED / "udev" / "90-abm-udisks-ignore.rules",
        kdir / "udev" / "90-abm-udisks-ignore.rules",
    )

    spec = """
%global debug_package %{nil}
%define __strip /bin/true
%define __os_install_post %{nil}

%define device halium-alphaplus
%define rpm_device %{device}

Name:           kernel-adaptation-%{rpm_device}
Summary:        Prebuilt Halium 13 kernel adaptation for LG G8 ThinQ (alphaplus)
Version:        4.14.355
Release:        1
Group:          System
License:        GPLv2
AutoReqProv:    no
Provides:       kernel
Provides:       droid-hal-kernel
Provides:       droid-hal-img-boot
Provides:       droid-hal-img-recovery
Requires(pre):  kmod >= 9
Source:         %{name}-%{version}.tar.bz2

%description
%{summary}.

%prep
%setup -q -n %{name}-%{version}

%build
true

%install
rm -rf %{buildroot}
mkdir -p %{buildroot}/boot %{buildroot}/lib/modules %{buildroot}/lib/udev/rules.d
install -m 0644 prebuilt/partitions/boot.img %{buildroot}/boot/boot.img
cp -a prebuilt/system/usr/lib/modules/* %{buildroot}/lib/modules/
install -m 0644 udev/90-abm-udisks-ignore.rules %{buildroot}/lib/udev/rules.d/

%post
if [ -x /sbin/depmod ]; then
    /sbin/depmod -a 4.14.355-openela-perf+ || true
fi

int_groupadd() {
    name=$1
    id=$2
    if ! getent group $name >/dev/null; then
        if getent group $id >/dev/null; then
            other_name=$(getent group $id 2>/dev/null | cut -d":" -f1)
            groupmod -g $id -n $name $other_name || :
        else
            groupadd -g $id $name || :
        fi
    else
        groupmod -g $id $name || :
    fi
}

int_groupadd system      1000
int_groupadd radio       1001
int_groupadd bluetooth   1002
int_groupadd graphics    1003
int_groupadd input       1004
int_groupadd audio       1005
int_groupadd camera      1006
int_groupadd log         1007
int_groupadd compass     1008
int_groupadd mount       1009
int_groupadd wifi        1010
int_groupadd adb         1011
int_groupadd install     1012
int_groupadd media       1013
int_groupadd dhcp        1014
int_groupadd drm         1019
int_groupadd gps         1021
int_groupadd nfc         1027
int_groupadd shell       2000
int_groupadd cache       2001
int_groupadd diag        2002
int_groupadd net_bt_admin   3001
int_groupadd net_bt      3002
int_groupadd inet        3003
int_groupadd net_raw     3004
int_groupadd uhid        3011
int_groupadd misc        9998

useradd system     --uid 1000 -g system -r -s /sbin/nologin || true
useradd radio      --uid 1001 -g radio -r -s /sbin/nologin || true
useradd bluetooth  --uid 1002 -g bluetooth -r -s /sbin/nologin || true
useradd wifi       --uid 1010 -g wifi -r -s /sbin/nologin || true
useradd media      --uid 1013 -g media -r -s /sbin/nologin || true
useradd drm        --uid 1019 -g drm -r -s /sbin/nologin || true
useradd gps        --uid 1021 -g gps -r -s /sbin/nologin || true
useradd nfc        --uid 1027 -g nfc -r -s /sbin/nologin || true
useradd uhid       --uid 3011 -g nfc -r -s /sbin/nologin || true

%files
/boot/boot.img
/lib/modules
/lib/udev/rules.d/90-abm-udisks-ignore.rules
"""
    write(kdir / "rpm" / "kernel-adaptation-halium-alphaplus.spec", spec)


def setup_version_pkg() -> None:
    vdir = WORK / "droid-hal-version-halium-alphaplus"
    if not (vdir / "droid-hal-version").exists():
        vdir.mkdir(parents=True, exist_ok=True)
        subprocess.run(
            [
                "git",
                "clone",
                "https://github.com/mer-hybris/droid-hal-version.git",
                str(vdir / "droid-hal-version"),
            ],
            check=True,
        )

    spec = """
%define device halium-alphaplus
%define vendor lge

%define vendor_pretty LG
%define device_pretty G8 ThinQ

%define have_led 1

%include droid-hal-version/droid-hal-version.inc
"""
    write(vdir / "rpm" / "droid-hal-version-halium-alphaplus.spec", spec)


def setup_config_pkg() -> None:
    cdir = WORK / "droid-config-halium-alphaplus"
    if cdir.exists():
        shutil.rmtree(cdir)
    cdir.mkdir(parents=True)

    shutil.copytree(ALGIZ / "droid-configs-device", cdir / "droid-configs-device", symlinks=True)
    shutil.copy2(ALGIZ / "delete_file.list", cdir / "delete_file.list")

    spec = """
%define device halium-alphaplus
%define vendor lge

%define vendor_pretty LG
%define device_pretty G8 ThinQ

%define community_adaptation 1
%define out_of_image_files 1
%define disable_tools 1

# LG G8 ThinQ: 6.1" 3120x1440 => 4.5/6.1 * 1440/540 = 1.97 => 2.0
%define pixel_ratio 2.0

Provides: ofono-configs-binder
Provides: ofono-configs
Requires: droid-config-halium
AutoReqProv: no

%define ofono_enable_plugins bluez5,hfp_ag_bluez5
%define ofono_disable_plugins bluez4,dun_gw_bluez4,hfp_ag_bluez4,hfp_bluez4,dun_gw_bluez5,hfp_bluez5

%include droid-configs-device/droid-configs.inc
%include patterns/patterns-sailfish-device-adaptation-halium-alphaplus.inc
%include patterns/patterns-sailfish-device-configuration-halium-alphaplus.inc
"""
    write(cdir / "rpm" / "droid-config-halium-alphaplus.spec", spec)
    write(cdir / "out-of-image-files.files", "/boot/flash.sh\n")

    pat_adapt = """
%package -n patterns-sailfish-device-adaptation-halium-alphaplus
Summary: Sailfish HW Adaptation halium-alphaplus

Requires: kernel-adaptation-halium-alphaplus
Requires: droid-config-halium-alphaplus-sailfish
Requires: droid-config-halium-alphaplus-pulseaudio-settings
Requires: droid-config-halium-alphaplus-policy-settings
Requires: droid-config-halium-alphaplus-preinit-plugin
Requires: droid-config-halium-alphaplus-flashing
Requires: droid-config-halium-alphaplus-bluez5
Requires: droid-hal-version-halium-alphaplus

Requires: qt5-plugin-generic-evdev
Requires: libtls-padding

# Hybris packages
Requires: libhybris >= 0.0.5.48
Requires: libhybris-libEGL
Requires: libhybris-libGLESv2
Requires: libhybris-libwayland-egl

# Halium
Requires: lxc
Requires: halium-android-rootfs

# Bluetooth
Requires: bluez5-tools
Requires: bluebinder

# Ofono
Requires: ofono-binder-plugin
Requires: dummy_netd

# NFC
Requires: nfcd-binder-plugin
Requires: nfcd-mce-plugin
Requires: libgbinder-tools

# Vibra
Requires: libngf-qt5-qtfeedback
Requires: ngfd-plugin-droid-vibrator

# Sensors
Requires: hybris-libsensorfw-qt5

# Audio
Requires: pulseaudio-modules-droid
Requires: pulseaudio-modules-droid-hidl
Requires: audiosystem-passthrough-dummy-af
Requires: qt5-qtmultimedia-plugin-mediaservice-gstmediacapture

# Display / Wayland
Requires: qt5-qtwayland-wayland_egl
Requires: qt5-qpa-hwcomposer-plugin
Requires: qtscenegraph-adaptation

# GStreamer
Requires: gstreamer1.0
Requires: gstreamer1.0-plugins-good
Requires: gstreamer1.0-plugins-base
Requires: gstreamer1.0-plugins-bad
Requires: nemo-gstreamer1.0-interfaces
Requires: gstreamer1.0-droid
Requires: gmp-droid

# LEDs & USB & rfkill
Requires: mce-plugin-libhybris
Requires: usb-moded
Requires: rfkill

# GPS
Requires: geoclue-provider-hybris

%description -n patterns-sailfish-device-adaptation-halium-alphaplus
Pattern with packages for halium-alphaplus HW Adaptation

%files -n patterns-sailfish-device-adaptation-halium-alphaplus
"""
    write(cdir / "patterns" / "patterns-sailfish-device-adaptation-halium-alphaplus.inc", pat_adapt)

    pat_cfg = """
%package -n patterns-sailfish-device-configuration-halium-alphaplus
Summary: Sailfish Configuration halium-alphaplus

Requires: patterns-sailfish-device-configuration-common-halium-alphaplus
Requires: patterns-sailfish-device-adaptation-halium-alphaplus

Requires: patterns-sailfish-cellular-apps
Requires: patterns-sailfish-applications
Requires: patterns-sailfish-ui
Requires: patterns-sailfish-consumer-generic

Requires: sailfish-content-graphics-z%{icon_res}

Requires: jolla-rnd-device
Requires: jolla-developer-mode
Requires: openssh-server
Requires: openssh-clients
Requires: busybox-static
Requires: net-tools
Requires: strace

Requires: jolla-settings-system-nfc
Requires: jolla-settings-system-flashlight
Requires: jolla-settings-accounts-extensions-3rd-party-all
Requires: geoclue-provider-mlsdb
Requires: mapplauncherd-booster-silica-qt5-media
Requires: sailfish-connman-plugin-suspend

Recommends: vim-enhanced
Recommends: zypper
Recommends: gdb
Recommends: mce-tools

%description -n patterns-sailfish-device-configuration-halium-alphaplus
Pattern with packages for halium-alphaplus configurations

%files -n patterns-sailfish-device-configuration-halium-alphaplus
"""
    write(cdir / "patterns" / "patterns-sailfish-device-configuration-halium-alphaplus.inc", pat_cfg)

    sparse = cdir / "sparse"

    # FastbootD flash helper
    write(
        sparse / "boot" / "flash.sh",
        """
#!/bin/sh
echo "Flash via UBports FastbootD (slot _b):"
echo "  fastboot flash boot_b boot.img"
echo "  fastboot flash system_b root.img"
echo "  fastboot reboot"
""",
        mode=0o755,
    )

    # USB configfs & usb-moded (LG G8 uses configs/c.1, rndis.usb0, mtp.gs0)
    write(
        sparse / "etc" / "usb-moded" / "99-usb-moded-config-alphaplus.ini",
        """
[android]
iManufacturer = LG Electronics
iProduct = LG G8 ThinQ
idVendor = 18D1

[configfs]
gadget_base_directory = /sys/kernel/config/usb_gadget/g1
function_rndis        = rndis.usb0
function_mtp          = mtp.gs0
gadget_conf_directory = configs/c.1

[network]
interface = usb0

[udev]
android_tracking = 0
extcon_tracking = 1
""",
    )
    write(
        sparse / "etc" / "usb-moded" / "dyn-modes" / "99-connection_sharing.ini",
        """
[mode]
name = connection_sharing
module = none
network = 1
network_interface = usb0
appsync = 1

[options]
sysfs_value = rndis.usb0
idProduct = 0A02
nat = 1
""",
    )
    write(
        sparse / "usr" / "bin" / "droid" / "setup-configfs.sh",
        """
#!/bin/sh
if ! mountpoint -q /sys/kernel/config; then
    modprobe configfs 2>/dev/null || true
    mount -t configfs configfs /sys/kernel/config || exit 1
fi
modprobe libcomposite 2>/dev/null || true
n=0; while [ $n -lt 20 ] && [ ! -d /sys/kernel/config/usb_gadget ]; do sleep 0.5; n=$((n+1)); done
[ -d /sys/kernel/config/usb_gadget ] || exit 1

GADGET=/sys/kernel/config/usb_gadget/g1
mkdir -p $GADGET/strings/0x409
echo -n "0x18D1" > $GADGET/idVendor
echo -n "0xD001" > $GADGET/idProduct
echo -n "LGE-G820UM" > $GADGET/strings/0x409/serialnumber
echo -n "LG Electronics" > $GADGET/strings/0x409/manufacturer
echo -n "LG G8 ThinQ" > $GADGET/strings/0x409/product

mkdir -p $GADGET/functions/rndis.usb0
mkdir -p $GADGET/functions/mtp.gs0
mkdir -p $GADGET/configs/c.1/strings/0x409
echo -n "rndis" > $GADGET/configs/c.1/strings/0x409/configuration
ln -sf $GADGET/functions/rndis.usb0 $GADGET/configs/c.1/rndis.usb0
echo "" > $GADGET/UDC 2>/dev/null || true
ls /sys/class/udc | grep -v dummy | head -n 1 > $GADGET/UDC 2>/dev/null || true
exit 0
""",
        mode=0o755,
    )
    write(
        sparse / "usr" / "lib" / "systemd" / "system" / "setup-configfs.service",
        """
[Unit]
Description=Setup configfs USB gadget for LG G8
After=local-fs.target
Before=usb-moded.service

[Service]
Type=oneshot
ExecStart=/usr/bin/droid/setup-configfs.sh
RemainAfterExit=yes

[Install]
WantedBy=basic.target
""",
    )
    wants_basic = sparse / "usr" / "lib" / "systemd" / "system" / "basic.target.wants"
    wants_basic.mkdir(parents=True, exist_ok=True)
    os.symlink("../setup-configfs.service", wants_basic / "setup-configfs.service")

    # Halium setup local (no MTK audio_param hack)
    write(sparse / "usr" / "bin" / "droid" / "halium-setup-local.sh", "#!/bin/sh\nexit 0\n", mode=0o755)
    write(sparse / "usr" / "bin" / "droid" / "droid-misc.sh", "#!/bin/sh\nexit 0\n", mode=0o755)

    # WLAN & camera fix services (triggered after droid-hal-init.service)
    write(
        sparse / "usr" / "lib" / "systemd" / "system" / "wlan-on.service",
        """
[Unit]
Description=Enable Qualcomm built-in WLAN
After=droid-hal-init.service

[Service]
Type=oneshot
ExecStart=/bin/sh -c "sleep 5 && echo ON > /dev/wlan"
RemainAfterExit=yes

[Install]
WantedBy=multi-user.target
""",
    )
    write(
        sparse / "usr" / "lib" / "systemd" / "system" / "camera-provider-fix.service",
        """
[Unit]
Description=Restart Android camera provider and minimedia after boot
After=droid-hal-init.service

[Service]
Type=oneshot
ExecStart=/bin/sh -c "sleep 20 && /usr/bin/lxc-attach -n android -- /system/bin/sh -c 'PATH=/system/bin:/vendor/bin; setprop media.settings.xml /vendor/etc/media_profiles_vendor.xml; stop minimedia; stop camera_service; stop vendor.camera-provider-2-4; sleep 1; start vendor.camera-provider-2-4; sleep 2; start camera_service; start minimedia'"

[Install]
WantedBy=multi-user.target
""",
    )
    wants_mu = sparse / "usr" / "lib" / "systemd" / "system" / "multi-user.target.wants"
    wants_mu.mkdir(parents=True, exist_ok=True)
    os.symlink("../wlan-on.service", wants_mu / "wlan-on.service")
    os.symlink("../camera-provider-fix.service", wants_mu / "camera-provider-fix.service")

    # Hardware overlays from UT -> Sailfish
    (sparse / "etc" / "udev" / "rules.d").mkdir(parents=True, exist_ok=True)
    shutil.copy2(
        UT_OVERLAY / "etc" / "udev" / "rules.d" / "70-alphaplus.rules",
        sparse / "etc" / "udev" / "rules.d" / "70-alphaplus.rules",
    )
    (sparse / "etc" / "ofono" / "binder.d").mkdir(parents=True, exist_ok=True)
    shutil.copy2(
        UT_OVERLAY / "etc" / "ofono" / "binder.d" / "alphaplus.conf",
        sparse / "etc" / "ofono" / "binder.d" / "alphaplus.conf",
    )
    write(
        sparse / "etc" / "ofono" / "binder.conf",
        """
[Settings]
ExpectSlots = slot1
3GLTEHandover = false

[slot1]
path = /ril_0
slot = 0
radioInterface = 1.2
""",
    )
    (sparse / "etc" / "gbinder.d").mkdir(parents=True, exist_ok=True)
    shutil.copy2(
        UT_OVERLAY / "etc" / "gbinder.d" / "alphaplus.conf",
        sparse / "etc" / "gbinder.d" / "alphaplus.conf",
    )

    # /usr/share/halium-overlay
    h_ov = sparse / "usr" / "share" / "halium-overlay"
    (h_ov / "system" / "etc").mkdir(parents=True, exist_ok=True)
    (h_ov / "system" / "lib64").mkdir(parents=True, exist_ok=True)
    (h_ov / "vendor" / "bin").mkdir(parents=True, exist_ok=True)
    (h_ov / "vendor" / "etc").mkdir(parents=True, exist_ok=True)
    write(
        h_ov / "system" / "etc" / "prop.halium",
        """
ro.product.vendor.device=alphaplus
ro.product.model=LG G8 ThinQ
ro.product.vendor.model=LG G8 ThinQ
ro.product.vendor.manufacturer=LGE
wifi.interface=wlan0
ubuntu.widi.supported=true
""",
    )
    shutil.copy2(
        UT_OVERLAY / "var" / "lib" / "lxc" / "android" / "libaudioclient.so",
        h_ov / "system" / "lib64" / "libaudioclient.so",
    )
    shutil.copy2(
        UT_OVERLAY / "var" / "lib" / "lxc" / "android" / "vndservicemanager",
        h_ov / "vendor" / "bin" / "vndservicemanager",
    )
    shutil.copy2(
        UT_OVERLAY / "etc" / "audio_policy_configuration.xml",
        h_ov / "vendor" / "etc" / "audio_policy_configuration.xml",
    )

    # Display / compositor / hybris env / audio / sensors / vibra / nfc / firejail
    write(
        sparse / "var" / "lib" / "environment" / "compositor" / "droid-hal-device.conf",
        """
EGL_PLATFORM=hwcomposer
QT_QPA_PLATFORM=hwcomposer
QT_QPA_EGLFS_PHYSICAL_WIDTH=64
QT_QPA_EGLFS_PHYSICAL_HEIGHT=138
QT_QPA_FORCE_HWC2=true
LIPSTICK_OPTIONS="-plugin evdevtouch -plugin evdevkeyboard"
""",
    )
    write(
        sparse / "var" / "lib" / "environment" / "nemo" / "80-icu.conf",
        "HYBRIS_LD_LIBRARY_PATH=/system/apex/com.android.i18n/lib64\n",
    )
    write(
        sparse / "var" / "lib" / "environment" / "nemo" / "81-geoclue.conf",
        "GEOCLUE_HYBRIS_DISABLE_AIDL=1\n",
    )
    write(
        sparse / "etc" / "systemd" / "user" / "pulseaudio.service.d" / "envronment.conf",
        """
[Service]
Environment=HYBRIS_LD_LIBRARY_PATH=/system/apex/com.android.i18n/lib64/
""",
    )
    write(sparse / "etc" / "ld.so.preload", "/usr/lib64/libtls-padding.so\n")
    write(
        sparse / "etc" / "firejail" / "whitelist-common.local",
        """
whitelist /dev/kgsl-3d0
whitelist /dev/kgsl
whitelist /dev/adsprpc-smd
whitelist /dev/ion
whitelist /dev/hwbinder
whitelist /dev/__properties__
whitelist /dev/random
whitelist /dev/urandom
whitelist /dev/binder
whitelist /dev/socket/property_service
whitelist /dev/shm
whitelist /dev/ashmem
private-etc ld.so.preload
""",
    )
    def copy(src: Path, dst: Path) -> None:
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)

    copy(ALGIZ / "sparse" / "etc" / "libncicore.conf", sparse / "etc" / "libncicore.conf")
    copy(ALGIZ / "sparse" / "etc" / "gst-droid" / "gstdroidcodec.conf", sparse / "etc" / "gst-droid" / "gstdroidcodec.conf")
    copy(ALGIZ / "sparse" / "etc" / "ngfd" / "ngfd.ini", sparse / "etc" / "ngfd" / "ngfd.ini")
    copy(ALGIZ / "sparse" / "etc" / "sensorfw" / "primaryuse.conf", sparse / "etc" / "sensorfw" / "primaryuse.conf")
    copy(ALGIZ / "sparse" / "etc" / "pulse" / "arm_droid_card_custom.pa", sparse / "etc" / "pulse" / "arm_droid_card_custom.pa")

    # Kickstart file (< 3800 MB to fit LG G8 system_b = 3836 MiB)
    ks = """
# DisplayName: Jolla halium-alphaplus/@ARCH@ (devel) 1
# KickstartType: release
# SuggestedImageType: fs
# SuggestedArchitecture: aarch64

timezone --utc UTC

part / --fstype="ext4" --size=3500 --label=root

repo --name=adaptation-local-alphaplus --baseurl=file:///parentroot/mnt/wsl/halium/sailfish/local-repo/
repo --name=adaptation-community-halium13-@RELEASE@ --baseurl=http://repo.sailfishos.org/obs/nemo:/devel:/hw:/halium:/13/sailfish_latest_@ARCH@/
repo --name=adaptation-community-common-@RELEASE@ --baseurl=http://repo.sailfishos.org/obs/nemo:/devel:/hw:/common/sailfish_latest_@ARCH@/
repo --name=sailfishos-chum-@RELEASE@ --baseurl=http://repo.sailfishos.org/obs/sailfishos:/chum/5.1_@ARCH@/

repo --name=adaptation-common-@RELEASE@ --baseurl=https://releases.jolla.com/releases/@RELEASE@/jolla-hw/adaptation-common/@ARCH@/
repo --name=apps-@RELEASE@ --baseurl=https://releases.jolla.com/jolla-apps/@RELEASE@/@ARCH@/
repo --name=hotfixes-@RELEASE@ --baseurl=https://releases.jolla.com/releases/@RELEASE@/hotfixes/@ARCH@/
repo --name=jolla-@RELEASE@ --baseurl=https://releases.jolla.com/releases/@RELEASE@/jolla/@ARCH@/

%packages
patterns-sailfish-device-configuration-halium-alphaplus
%end

%attachment
/boot/boot.img
/boot/flash.sh
/etc/hw-release
droid-config-halium-alphaplus-out-of-image-files
%end

%pre
export SSU_RELEASE_TYPE=release
touch $INSTALL_ROOT/.bootstrap
%end

%post
export SSU_RELEASE_TYPE=release
rm -f /var/lib/rpm/__db*
rpm --rebuilddb

rm -f /.bootstrap

export LANG=en_US.UTF-8
export LC_COLLATE=en_US.UTF-8
export GSETTINGS_BACKEND=gconf

UID_MIN=$(grep "^UID_MIN" /etc/login.defs | tr -s " " | cut -d " " -f2)
DEVICEUSER=$(getent passwd $UID_MIN | sed 's/:.*//')

if [ -x /usr/bin/oneshot ]; then
   /usr/bin/oneshot --mic
   su -c "/usr/bin/oneshot --mic" $DEVICEUSER
fi

[ -n "@RELEASE@" ] && ssu release @RELEASE@
ssu mode 4

# Required so Halium initramfs mounts system_b read-write
touch /.writable_image
%end

%post --nochroot
export SSU_RELEASE_TYPE=release
if [ -n "$IMG_NAME" ]; then
    echo "BUILD: $IMG_NAME" >> $INSTALL_ROOT/etc/meego-release
fi
%end
"""
    write(
        sparse / "usr" / "share" / "kickstarts" / "Jolla-@RELEASE@-halium-alphaplus-devel-@ARCH@.ks",
        ks,
    )


if __name__ == "__main__":
    setup_kernel_pkg()
    setup_version_pkg()
    setup_config_pkg()
    print("OK: Created kernel-adaptation-halium-alphaplus, droid-hal-version-halium-alphaplus, and droid-config-halium-alphaplus")
