# Installing Sailfish OS 5.1.0.11 (Pispala) on LG G8 ThinQ (`alphaplus`)
> **Note:** Core hardware (display, touch/DT2W, audio, camera, Wi-Fi, Bluetooth, GPS, mobile data, vibration, MTP, offline charging) is working; voice calls/VoLTE, Wi-Fi hotspot, and fingerprint sensor are still in progress. See [README.md](README.md) for the full feature matrix.
> Flashing overwrites your active `boot` and `system` partitions, and formatting `userdata` wipes all internal data.
> Always keep **EDL (9008)** access ready and a verified backup of `persist`, `modemst1`, `modemst2`, and `fsg` before modifying anything.
---
## Prerequisites
- **Device:** LG G8 ThinQ (`LM-G820UM` tested; other variants untested).
- **Bootloader:** Unlocked bootloader.
- **Base firmware / Vendor:** **LineageOS 20** (Android 13) installed on the target slot (provides matching `vendor`, `modem`, `dsp`, and Halium 13 blobs).
- **Backups:** Verified dumps of `persist`, `modemst1`, `modemst2`, `fsg`, and your current `boot` partition.
- **Tools:** `adb` / `fastboot` (with FastbootD / UBports recovery or TWRP) on your PC.
> **Why there is no separate recovery partition:** On normal boots, the LG ABL appends `skip_initramfs`. Kernel commit [`3432889d`](https://gitlab.com/linkz-group/kernel-lge-sm8150/-/commit/3432889d) forces the kernel to unpack the Halium initramfs while keeping `skip_initramfs` readable in `/proc/cmdline`.
---
## 1. Building from Source (Sailfish Platform SDK)
> **Note:** Do **not** run `build_alphaplus_setup.py` on this repository — that was the initial bootstrap generator from UBports artifacts and will delete and overwrite the `droid-config-halium-alphaplus` and `kernel-adaptation-halium-alphaplus` directories.
Inside the **Sailfish Platform SDK (`sfossdk`)** with the `SailfishOS-latest-aarch64` target configured:
```bash
cd /parentroot/path/to/sailfish-halium-alphaplus
./build_sailfish.sh
```
This builds `kernel-adaptation-halium-alphaplus`, `droid-config-halium-alphaplus`, `ngfd-plugin-vibrator-aidl`, `pulseaudio-modules-droid`, `pulseaudio-modules-droid-hidl`, and `droid-hal-version-halium-alphaplus`, creates a local RPM repository under `_build/local-repo/`, and runs `mic` to generate the flashable images in:
```text
_build/out/sfe-halium-alphaplus-5.1.0.11/
├── boot.img
├── root.img
└── ...
```
If flashing with `fastboot` and your bootloader/fastbootd requires an Android sparse image for `system`, convert `root.img` first (on your host Linux/WSL with `android-sdk-libsparse-utils` / `img2simg`):
```bash
img2simg _build/out/sfe-halium-alphaplus-5.1.0.11/root.img _build/out/sfe-halium-alphaplus-5.1.0.11/sailfish-root.img
```
---
## 2. Partition Layout & Flashing
Check your active slot (the slot that holds LineageOS 20 `vendor`, e.g., `_b`):
```bash
fastboot getvar current-slot
```
### A. Format `userdata` as plain `ext4`
Stock/Android `userdata` uses FBE + metadata encryption, which the Halium 4.14 initrd cannot mount. From recovery ADB shell, format `userdata` as plain `ext4` **without** `orphan_file` (required for kernel 4.14 compatibility):
```sh
mkfs.ext4 -O ^orphan_file /dev/block/by-name/userdata
```
> **Warning:** Booting Android/LineageOS later with plain `ext4` `userdata` may cause Android to reformat it and wipe Sailfish OS.
### B. Flash `boot.img` and `root.img`
Replace `_b` with your active slot (`_a` or `_b`) if needed:
**Option 1 — Via FastbootD / Fastboot:**
```bash
fastboot flash boot_b boot.img
fastboot flash system_b sailfish-root.img
fastboot reboot
```
**Option 2 — Via Recovery ADB shell (`dd` using raw `root.img`):**
```sh
dd if=/path/to/boot.img of=/dev/block/by-name/boot_b bs=4M status=progress
dd if=/path/to/root.img of=/dev/block/by-name/system_b bs=4M status=progress
sync
reboot
```
*(Ensure vbmeta verification is disabled if coming directly from stock firmware.)*
---
## 3. First Boot & USB SSH Access (`192.168.2.15`)
1. Boot the phone and wait ~30–60 seconds for Halium LXC and Lipstick UI to come up.
2. Complete the initial Sailfish OS startup wizard (language, security code/password).
3. Connect the phone to your PC via USB. The USB gadget exposes RNDIS networking (`rndis0`, device IP `192.168.2.15`).
   - **Linux:** A `usb0`/`rndis0` interface appears automatically (`192.168.2.x`).
   - **Windows:** If Windows enumerates the device under USB Mass Storage or an unrecognized device in Device Manager, update its driver manually (**Browse my computer -> Let me pick from a list -> Network adapters -> Remote NDIS Compatible Device**).
4. Connect over SSH:
   ```bash
   ssh defaultuser@192.168.2.15
   # or, if root SSH / developer mode is enabled:
   ssh root@192.168.2.15
   ```
---
## 4. Notes on Runtime Firmware Copy
Proprietary Qualcomm IPA and Wi-Fi firmware blobs are **not** bundled in this repository. On boot, `halium-setup-local.sh` and `wlan-on.service` automatically copy the required files from `/vendor/firmware/` into `/lib/firmware/` before enabling `/dev/wlan`.
---
## 5. Credits & References
- Sailfish OS / Jolla & Mer / Nemo Mobile (`droid-hal-version`, `droid-configs`, `pulseaudio-modules-droid`)
- Halium Project & UBports `alphaplus` Halium 13.0 reference tree
- LineageOS `android_kernel_lge_sm8150`
