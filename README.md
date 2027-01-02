# Sailfish OS on the LG G8 ThinQ (`alphaplus`)

## Branches & Repository Layout

- `main`: Sailfish OS 5.1.0.11 (Pispala) adaptation over Halium 13.0 (`droid-config-halium-alphaplus`, `kernel-adaptation-halium-alphaplus`, `droid-hal-version-halium-alphaplus`).
- Related Ubuntu Touch port: `halium-13.0` (tested base).
- Kernel (`sailfish-hybris` & `halium-13.0-ksu` for Waydroid KernelSU-Next): [GitLab](https://gitlab.com/linkz-group/Linkz-project/-/tree/halium-13.0-ksu) / [GitHub](https://github.com/linkz1201/kernel-lge-sm8150/tree/halium-13.0-ksu)

## Installation & Building

- Build and flashing instructions: **[INSTALL.md](INSTALL.md)**
- Build everything from this monorepo inside Sailfish Platform SDK (`sfossdk`): `./build_sailfish.sh
- Waydroid root with KernelSU-Next (`legacy`, also compatible with UBports): **[WAYDROID_ROOT_KERNELSU.md](WAYDROID_ROOT_KERNELSU.md)**`

## Current capabilities

Base: **Sailfish OS 5.1.0.11 (Pispala)** over **Halium 13.0**, kernel `4.14.355-openela-perf+`.

Sailfish OS boots to the Lipstick UI over the Halium 13 base. While the LG G8 ABL passes `skip_initramfs` on normal boots and lacks a separate recovery partition or stock fastboot, kernel commit `3432889d` (`init: ignore skip_initramfs from bootloader for Halium`) forces the kernel to always unpack the initramfs while keeping `skip_initramfs` readable in `/proc/cmdline`, removing that bootloader limitation once paired with a unified boot/recovery ramdisk.

| Status | Meaning |
| :--- | :--- |
| `+` | Working |
| `+-` | Partially working / theoretically working (needs field testing) |
| `-` | Not working (hardware is present) |
| `x` | No hardware on this device |
| `?` | Not yet tested |

### Actors

| Feature | Status |
| :--- | :--- |
| Manual screen brightness | `+` |
| Notification LED | `x` |
| Flashlight / torch | `+` |
| Vibration | `+` |

### Camera

| Feature | Status |
| :--- | :--- |
| Flash | `+` |
| Photo capture | `+` |
| Video capture | `+` |
| Front/rear camera switching | `+` |

### Cellular

| Feature | Status |
| :--- | :--- |
| Carrier name display | `+` |
| Mobile data (LTE) | `+` |
| Dual SIM | `x` |
| Calls (3G/2G CSFB & VoLTE) | `-` |
| VoLTE | `-` |
| MMS | `?` |
| SIM PIN unlock | `?` |
| SMS | `+-` |
| Call audio routing (earpiece/speaker/headset) | `?` |
| Voice call audio | `?` |
| In-call volume control | `?` |

### Endurance

| Feature | Status |
| :--- | :--- |
| Battery lifetime test | `?` |
| No spontaneous reboots | `+` |

### GPU & Display

| Feature | Status |
| :--- | :--- |
| GPU-accelerated UI at boot (`hwcomposer`) | `+` |
| Display cutout (notch) & rounded corners | `+` |
| Hardware video decode acceleration | `+` | *(`msm_vidc` / `droidvdec` works for HEVC/VP8/VP9/MPEG-4; `video/avc=0` in `gstdroidcodec.conf` uses `avdec_h264`)* |

### Misc

| Feature | Status |
| :--- | :--- |
| Battery percentage display | `+` |
| Charging while powered off (`ACT_DEAD`) | `+` |
| Charging while powered on | `+` |
| Custom recovery (unified boot/recovery ramdisk) | `+` |
| Clock keeps time (RTC) | `+` |
| SD card slot | `+` |
| Shutdown / power off | `+` |
| Wireless (Qi) charging | `+` |
| Wireless external display (e.g. Miracast) | `?` |

### Network

| Feature | Status |
| :--- | :--- |
| Airplane mode | `+` |
| Bluetooth | `+` |
| FM radio | `-` |
| Wi-Fi hotspot | `-` | *(USB tethering works; AP associates/DHCP locally, internet sharing not working)* |
| NFC | `+-` |
| Wi-Fi | `+` |

### Sensors

| Feature | Status |
| :--- | :--- |
| Automatic screen brightness | `+` |
| Fingerprint sensor | `-` |
| GPS / location | `+` |
| Proximity sensor (screen blanking during calls) | `+-` | *(Sensor + `sensorfwd`/`mce` `OPEN`/`CLOSED` verified; in-call blanking untested until voice calls connect)* |
| Screen auto-rotation | `+` |
| Touchscreen | `+` |
| Double-tap to wake | `+` |

### Sound

| Feature | Status |
| :--- | :--- |
| Wired earphone output | `+` |
| Loudspeaker | `+` |
| Microphone | `+` |
| Media volume control | `+` |

### USB

| Feature | Status |
| :--- | :--- |
| MTP file transfer (`ffs.mtp` / `buteo-mtp`) | `+` |
| SSH / USB networking (`192.168.2.15` over RNDIS) | `+` |
| USB tethering | `+` |
| Wired external display (USB-C video out) | `?` |

## Modem & RIL Notes (`ofono` / `qcrild`)

- **LTE vs. 3G/2G (`LM-G820UM` `SPR_US` findings):**
  - On the tested GSM/LTE SIM (`70802` / Tigo, verified on a reference Pixel 6a with VoLTE disabled and working voice on UMTS Band 5 `850 MHz` `UARFCN 4357` and GSM-850 `ARFCN 129`), the LG G8 registers cleanly on LTE (`"registered"`, `lte`) and activates `rmnet_data0` mobile data when `AutoConnect=true` is enabled in ConnMan.
  - **Air-interface scan (`QMI NAS 0x0021`):** Direct QMI NAS network scanning over QRTR (`AF_QIPCRTR`) detects both LTE (`8`) and UMTS (`5`) networks for `70802` (`TIGO`) and `70801` (`ClaroHND`), confirming the RF front-end sees local 3G carriers.
  - **CSFB trigger vs. 3G/2G attach failure:** By default, the modem's Sprint (`SPR_US`) profile leaves QMI NAS (`0x0034`) in **Data-Centric + PS Preferred** (`usage_setting=1`, `voice_domain_pref=3`), and `/etc/ofono/binder.conf` sets `3GLTEHandover = false`. With `imsradio0` unregistered (`state: 3`), `Dial` stays in `"dialing"` on LTE until `INVALID_MODEM_STATE`. Switching `voice_domain_pref` to `CS_ONLY` (`0`) via QMI NAS *does* trigger CSFB from LTE (`08`) to UMTS (`05`) when dialing, **but the modem fails to camp/register on 3G or 2G**, dropping to `NO_SRV` (`04`) or `Status: "denied"` on a neighboring `708001` UMTS cell (`LAC 1460`, `CellId 26350420`) — even when forcing `WCDMA-only` (`0x0008`), `GSM-only` (`0x0004`), or locking WCDMA Band 5 (`850 MHz`).
  - **MBN / `QMI PDC` test (`row_na` vs. `sprint/row_comm`):** `/android/data/vendor/radio/qcril.db` ships with an empty `qcril_sw_mbn_mcc_mnc_table`, leaving modem EFS on `na/cdma/sprint/row_comm/mcfg_sw.mbn`. Loading and activating `na/row/row_na/mcfg_sw.mbn` (which includes MCC `708`, `GSM WCDMA LTE` policy, and `cdma_less`) via QMI PDC cleanly applied the GSM/WCDMA/LTE policy across reboot and restored LTE, **but did not resolve 3G (`UMTS`) registration or `*611` CSFB calls** on this `LM-G820UM` (`SPR_US`) hardware, pointing to variant RF/NV calibration limits on `SPR_US`.
- **IMS / VoLTE:** `org.ofono.IpMultimediaSystem` currently reports `Registered: false`, `VoiceCapable: false`, and `SmsCapable: false`. Without VoLTE or working 3G/2G circuit-switched registration, cellular voice calls do not go through on non-VoLTE GSM/UMTS carriers.
- **Vendor HAL / `qcrild` logs:** Inside the Halium container (`lxc-attach -n android -- logcat -b radio`), LG radio indications show null callbacks (`mLgeRadioIndication == NULL`, `sendLgeSignalStrength` / `rrcStateInd` null indications), `LgeNasExtModule` skips LG-specific properties due to a Google CTS/VTS Test NT code, and `Diag_Lib` reports `rat=0` when off LTE. `org.nemomobile.ofono.CellInfo.GetCells` currently returns an empty list.

### Quick `ofono` & Radio Log Commands

    dbus-send --system --print-reply --dest=org.ofono /ril_0 org.ofono.RadioSettings.GetProperties
    dbus-send --system --print-reply --dest=org.ofono /ril_0 org.ofono.NetworkRegistration.GetProperties
    dbus-send --system --print-reply --dest=org.ofono /ril_0 org.ofono.IpMultimediaSystem.GetProperties

Restore LTE preference if left on `umts` or `gsm`:

    dbus-send --system --print-reply --dest=org.ofono /ril_0 \
      org.ofono.RadioSettings.SetProperty string:"TechnologyPreference" variant:string:"lte"

Capture `logcat -b radio` safely from Sailfish (`timeout` is not present by default):

    lxc-attach -n android -- logcat -b radio -d | tail -n 30 > /tmp/radio.log 2>&1 &
    PID=$!
    sleep 4
    kill $PID 2>/dev/null || true
    cat /tmp/radio.log
    rm -f /tmp/radio.log

### VoLTE / IMS Status

**Current status:** Non-functional (`org.ofono.IpMultimediaSystem` remains at `Registered: false`, `VoiceCapable: false`, `SmsCapable: false`).

#### What works
- **`ims` PDN / APN:** Context `/ril_0/context3` (`Type: ims`, `AccessPointName: ims`) activates properly and receives a real IPv4 address on `rmnet_data1` (`<UP,LOWER_UP>`).
- **Native Qualcomm and LG daemons:** `imsqmidaemon`, `imsrcsd`, `imsdatadaemon`, `ims_rtp_daemon`, `vendor.lge.hardware.vss_ims@1.0-service`, and `qcrild` start and run inside the Halium container.
- **oFono QTI extension:** Installing `ofono-binder-plugin-ext-qti` and restarting `ofono` exposes `org.ofono.IpMultimediaSystem` on D-Bus, and the Sailfish OS UI displays the VoLTE status (`not registered`). Logs confirm real bidirectional communication with `vendor.qti.hardware.radio.ims@1.0/1.2::IImsRadio` (`requestRegistrationChange`, `getImsRegistrationState`, and `qti_ims_result_request_complete: 2` responses, along with `@1.2` indications not yet mapped by the plugin).

#### Cause of the blocker
> **Upstream vendor limitation:** VoLTE does not work on the underlying **LineageOS 20** base either — on LG G8 (`alphaplus`), IMS/VoLTE currently only works on stock **LG UX**.

Even with `rmnet_data1` up and `requestRegistrationChange` sent, the modem responds with `QtiRadioRegInfo state:3` (`NOT_REGISTERED`) and no SIP error code (`error_code: 2147483647`).

On the tested LG/Qualcomm devices (`alphaplus` and reference on `timelm`/V60), the high-level VoLTE/IMS logic lives inside a privileged Android framework APK (`ims6.apk` on stock or `ImsStack.apk` / `com.android.imsstack` on AOSP, paired with `CarrierConfig` overrides). In Sailfish OS + Halium 13, there is no Android runtime/framework executing that upper-layer SIP/IMS client, so `ofono-binder-plugin-ext-qti` alone cannot complete IMS registration over the active bearer.

### `g8-ims-bridge` (direct `hwbinder` probe)
- **Status:** Compiles and packages cleanly into an RPM on Sailfish OS (`API level 33`, `libgbinder`).
- **Result:** Resolves `vendor.lge.hardware.vss_ims@1.0::IVssIms/default` and `vendor.qti.hardware.radio.ims@1.6::IImsRadio/imsradio0` (via `@1.0`) and completes `oneway` transactions (`gbinder_client_new_request2` + `gbinder_client_transact_sync_oneway`) with `tx_oneway=0`, exit code `0`, and no new `enforceInterface` or `hw-Parcel` warnings in `logcat`.
