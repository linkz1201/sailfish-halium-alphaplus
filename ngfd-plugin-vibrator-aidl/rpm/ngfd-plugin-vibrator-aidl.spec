Name:           ngfd-plugin-vibrator-aidl
Version:        0.1.0
Release:        1
Summary:        AIDL IVibrator ngfd plugin via libgbinder for LG G8 ThinQ
License:        LGPLv2+
BuildRequires:  pkgconfig(ngf-plugin)
BuildRequires:  pkgconfig(libgbinder)
BuildRequires:  pkgconfig(glib-2.0)
Requires:       ngfd >= 1.0
Requires:       libgbinder >= 1.1

%description
Provides haptic feedback for ngfd by talking to Android AIDL android.hardware.vibrator.IVibrator/default over libgbinder.

%build
%make_build

%install
rm -rf %{buildroot}
mkdir -p %{buildroot}%{_libdir}/ngf
mkdir -p %{buildroot}%{_datadir}/ngfd/plugins.d
install -m 0755 libngfd_vibrator-aidl.so %{buildroot}%{_libdir}/ngf/libngfd_vibrator-aidl.so
install -m 0644 50-vibrator-aidl.ini %{buildroot}%{_datadir}/ngfd/plugins.d/50-vibrator-aidl.ini

%files
%{_libdir}/ngf/libngfd_vibrator-aidl.so
%{_datadir}/ngfd/plugins.d/50-vibrator-aidl.ini
