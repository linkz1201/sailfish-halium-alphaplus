# Sailfish OS on the LG G8 ThinQ (`alphaplus`)

## Branches & Repository Layout

- `main`: Sailfish OS 5.1.0.11 (Pispala) adaptation over Halium 13.0 (`droid-config-halium-alphaplus`, `kernel-adaptation-halium-alphaplus`, `droid-hal-version-halium-alphaplus`).
- Related Ubuntu Touch port: `halium-13.0` (tested base).

## Installation & Building

- Build and flashing instructions: **[INSTALL.md](INSTALL.md)**
- Build everything from this monorepo inside Sailfish Platform SDK (`sfossdk`): `./build_sailfish.sh`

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
| Manual screen brightness | `?` |
| Notification LED | `x` |
| Flashlight / torch | `?` |
| Vibration | `?` |

### Camera

| Feature | Status |
| :--- | :--- |
| Flash | `?` |
| Photo capture | `+` |
| Video capture | `+` |
| Front/rear camera switching | `+` |

### Cellular

| Feature | Status |
| :--- | :--- |
| Carrier name display | `+-` |
| Mobile data | `+-` |
| Dual SIM | `x` |
| Calls | `+-` |
| VoLTE | `x` |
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

### GPU

| Feature | Status |
| :--- | :--- |
| GPU-accelerated UI at boot | `+` |
| Hardware video decode acceleration | `?` |

### Misc

| Feature | Status |
| :--- | :--- |
| Battery percentage display | `+` |
| Charging while powered off | `?` |
| Charging while powered on | `+` |
| Custom recovery | `+` |
| Clock keeps time (RTC) | `+` |
| SD card slot | `?` |
| Shutdown / power off | `+` |
| Wireless (Qi) charging | `?` |
| Wireless external display (e.g. Miracast) | `?` |

### Network

| Feature | Status |
| :--- | :--- |
| Bluetooth | `+` |
| Airplane mode | `?` |
| FM radio | `-` |
| Wi-Fi hotspot | `?` |
| NFC | `+-` |
| Wi-Fi | `+` |

### Sensors

| Feature | Status |
| :--- | :--- |
| Automatic screen brightness | `?` |
| Fingerprint sensor | `-` |
| GPS / location | `?` |
| Proximity sensor (screen blanking during calls) | `?` |
| Screen auto-rotation | `?` |
| Touchscreen | `+` |
| Double-tap to wake | `-` |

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
| MTP file transfer | `?` |
| SSH / USB networking (`192.168.2.15`) | `+` |
| Wired external display (USB-C video out) | `?` |
