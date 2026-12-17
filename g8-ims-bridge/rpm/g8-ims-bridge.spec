Name:           g8-ims-bridge
Version:        0.1.0
Release:        1
Summary:        IMS/VSS hwbinder bridge for LG G8 ThinQ on Sailfish OS
License:        GPLv2
BuildRequires:  libgbinder-devel
BuildRequires:  libglibutil-devel
BuildRequires:  glib2-devel

%description
Connects to LG IVssIms@1.0 and Qualcomm IImsRadio@1.6 over hwbinder using libgbinder.

%build
%make_build

%install
rm -rf %{buildroot}
mkdir -p %{buildroot}%{_bindir}
install -m 0755 g8-ims-bridge %{buildroot}%{_bindir}/g8-ims-bridge

%files
%{_bindir}/g8-ims-bridge
