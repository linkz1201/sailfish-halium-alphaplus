#!/bin/sh
chmod 0666 /dev/binderfs/*binder /dev/binderfs/anbox-* 2>/dev/null || true
# Copy Qualcomm IPA / Wi-Fi firmware from vendor at runtime (no proprietary blobs in git)
if [ -L /lib/firmware ]; then
    rm -f /lib/firmware
fi
if [ -d /vendor/firmware ]; then
    mkdir -p /lib/firmware/wlan/qca_cld
    for f in /vendor/firmware/ipa_fws.* /vendor/firmware/ipa_uc.*; do
        [ -e "$f" ] && [ ! -e "/lib/firmware/$(basename "$f")" ] && cp -L "$f" /lib/firmware/ 2>/dev/null || true
    done
    for f in WCNSS_qcom_cfg.ini bdwlan.bin bdwlan_ch0.bin bdwlan_ch1.bin wlan_mac.bin; do
        [ -e "/vendor/firmware/wlan/qca_cld/$f" ] && [ ! -e "/lib/firmware/wlan/qca_cld/$f" ] && \
            cp -L "/vendor/firmware/wlan/qca_cld/$f" /lib/firmware/wlan/qca_cld/ 2>/dev/null || true
    done
fi
echo 1 > /dev/ipa 2>/dev/null || true
