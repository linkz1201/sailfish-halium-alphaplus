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
