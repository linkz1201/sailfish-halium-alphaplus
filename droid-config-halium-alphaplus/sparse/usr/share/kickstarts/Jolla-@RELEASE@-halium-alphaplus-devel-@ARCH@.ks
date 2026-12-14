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

# Qualcomm configfs RNDIS creates rndis0 instead of usb0
if [ -f /etc/usb-moded/dyn-modes/developer_mode-android.ini ]; then
    sed -i 's/network_interface = usb0/network_interface = rndis0/g' /etc/usb-moded/dyn-modes/developer_mode-android.ini
fi
%end

%post --nochroot
export SSU_RELEASE_TYPE=release
if [ -n "$IMG_NAME" ]; then
    echo "BUILD: $IMG_NAME" >> $INSTALL_ROOT/etc/meego-release
fi
%end
