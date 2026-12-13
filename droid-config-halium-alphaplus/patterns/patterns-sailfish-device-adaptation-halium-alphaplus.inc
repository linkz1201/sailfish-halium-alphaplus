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
Requires: hybris-libsensorfw-qt5-binder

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
