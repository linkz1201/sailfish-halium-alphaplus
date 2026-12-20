# Waydroid Root via KernelSU-Next (`legacy`) on LG G8 ThinQ (`alphaplus`)

This guide explains how **KernelSU-Next (`legacy` branch)** is integrated into the `4.14.355` kernel for **Waydroid** on **Sailfish OS 5.1**, and how the same kernel branch applies to **UBports (Ubuntu Touch `halium-13.0`)**.

---

## 1. Kernel Adaptation (`halium-13.0-ksu` branch)

- **GitLab:** https://gitlab.com/linkz-group/Linkz-project/-/tree/halium-13.0-ksu
- **GitHub:** https://github.com/linkz1201/kernel-lge-sm8150/tree/halium-13.0-ksu
- **`uname -a`:** `4.14.355-openela-perf-ksu-next+`

Key changes over the base Halium 13 kernel (`halium-13.0` / `sailfish-hybris`):

1. **Manual Hooks (`CONFIG_KSU_MANUAL_HOOK=y`):** `CONFIG_KPROBES` is disabled on this `4.14.355` tree, so KernelSU-Next (`legacy`) uses manual hooks in `kernel/reboot.c`, `fs/exec.c`, `fs/open.c`, `fs/stat.c`, `fs/read_write.c`, and `drivers/input/input.c` (plus `can_umount` / `path_umount` and `seccomp.filter_count` backports).
2. **`selinux=0` (`security=apparmor`) Safety Guards:** Halium 13 boots with `selinux=0 apparmor=1 security=apparmor`, so `cred->security` belongs to AppArmor and SELinux `policydb` is uninitialized. `selinux.c`, `rules.c` (both `< 5.10` `#else` and `>= 5.10` `handle_sepolicy` paths), `selinux_hide.c`, and `extras.c` (`selinux_is_enabled()`) guard SELinux calls and fall back to UID/comm checks so modules carrying `sepolicy.rule` do not panic the kernel.
3. **Halium vs. Waydroid LXC Isolation:** Two LXC containers share the host kernel (`android` for Halium HALs and `waydroid`). `ksud_integration.c` checks `utsname()->nodename == "waydroid"` so Halium LXC never intercepts or disables the boot/init hooks needed by Waydroid.
4. **UAPI Alignment (`v5`):** `KERNEL_SU_UAPI_VERSION` is set to `5` in `drivers/kernelsu/include/uapi/supercall.h` and `Kbuild` defaults to `KSU_VERSION=30300` / `v3.0.0-legacy`, matching **KernelSU-Next Manager v3.4.2** (`33355-5`).

---

## 2. Waydroid Container & Userspace Setup (Sailfish OS)

1. Allow `su` privilege escalation in `/var/lib/waydroid/lxc/waydroid/config`:
   - Change `lxc.no_new_privs = 1` to `lxc.no_new_privs = 0`
2. Expose loop devices in `/var/lib/waydroid/lxc/waydroid/config_nodes`:
   - Bind-mount `/dev/loop-control`, `/dev/loop0`..`/dev/loop7`, and `/dev/loop0`..`/dev/loop3` -> `dev/block/loop0`..`loop3` (`none bind,create=file,optional 0 0`).
3. Extract `lib/arm64-v8a/libksud.so` from `KernelSU_Next_v3.4.2_33355-release.apk` on your PC and copy it to `/home/defaultuser/.local/share/waydroid/data/adb/ksud` (`chmod 0755`) on the phone (`unzip` is not installed by default on Sailfish OS).
4. **Automatic Module Boot (`Seccomp: 2` Bypass via LXC Host Hook):**
   - Android `init` (`PID 1`) runs with `Seccomp: 2` and kills child `/data/adb/ksud` invocations with `SIGSYS` (`Bad system call`), whereas `lxc-attach` from the Sailfish host runs with `Seccomp: 0`.
   - Create `/usr/local/sbin/waydroid-ksu-boot.sh` to wait for Waydroid attach and pipe `/data/adb/ksud post-fs-data`, `/data/adb/ksud services`, and (after `sys.boot_completed=1`) `/data/adb/ksud boot-completed` into `/system/bin/sh` via `stdin` (redirecting `>/dev/null 2>&1 </dev/null` so background daemons do not block `lxc-attach`).
   - Trigger it non-blocking from `/usr/local/sbin/waydroid-ksu-hook.sh` (`systemd-run --no-block /usr/local/sbin/waydroid-ksu-boot.sh`) and append to `/var/lib/waydroid/lxc/waydroid/config`:

         lxc.hook.version = 1
         lxc.hook.start-host = /usr/local/sbin/waydroid-ksu-hook.sh

   - Verified at Waydroid startup with **Zygisk Next 1.5.3** (`zn-daemon`, `inject_state: 1`), **FALCON TRICKY** (`supervisor` / `TEESimulator-RS`), and **FALCON INTEGRITY FIX** (`modules_with_issue: 0`). *(If you install modules that overlay `/system` or `/vendor` files, also install a metamodule such as `meta-overlayfs`.)*
5. Install `/lib/modules/4.14.355-openela-perf-ksu-next+` (`depmod -a`), flash the `halium-13.0-ksu` `boot.img`, restart `waydroid-container`, start Waydroid, and install `KernelSU_Next_v3.4.2_33355-release.apk`.

> **Tip (Sailfish SSH -> Waydroid shell):** `lxc-attach` / `waydroid shell` on Sailfish drops extra `-c` arguments; pipe commands over `stdin` instead:
> `printf "id
" | lxc-attach -P /var/lib/waydroid/lxc -n waydroid -- /system/bin/sh`

---

## 3. Using This on UBports (Ubuntu Touch `halium-13.0`)

**Yes — it works on UBports (`halium-13.0`) too**, since both ports use the same `Linkz-project` kernel, `selinux=0 apparmor=1` cmdline, and Halium 13 Waydroid LXC layout:

1. In `device_alphaplus/deviceinfo`, set `deviceinfo_kernel_source_branch="halium-13.0-ksu"` and rebuild with `./build.sh` so `boot.img` and `/lib/modules/4.14.355-openela-perf-ksu-next+` are included in the Ubuntu Touch rootfs.
2. Apply the same Waydroid LXC edits (`lxc.no_new_privs = 0`, `/dev/loop*` bind-mounts, and the `lxc.hook.start-host` boot hook) and copy `libksud.so` to `/home/phablet/.local/share/waydroid/data/adb/ksud`.
