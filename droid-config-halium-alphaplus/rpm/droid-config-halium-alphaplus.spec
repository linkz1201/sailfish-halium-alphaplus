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
