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
