# Waydroid Root via KernelSU-Next () on LG G8 ThinQ ()

This guide explains how **KernelSU-Next ( branch)** is integrated into the  kernel for **Waydroid** on **Sailfish OS 5.1**, and how the same kernel branch applies to **UBports (Ubuntu Touch )**.

---

## 1. Kernel Adaptation ( branch)

- **GitLab:** https://gitlab.com/linkz-group/Linkz-project/-/tree/halium-13.0-ksu
- **GitHub:** https://github.com/linkz1201/kernel-lge-sm8150/tree/halium-13.0-ksu
- **Linux DESKTOP-O02V10U 6.18.58.1-microsoft-standard-WSL2 #1 SMP PREEMPT_DYNAMIC Tue Oct 27 00:24:11 UTC 2026 x86_64 GNU/Linux:** 

Key changes over the base Halium 13 kernel ( / ):

1. **Manual Hooks ():**  is disabled on this  tree, so KernelSU-Next () uses manual hooks in , , , , , and  (plus  /  and  backports).
2. ** () Safety Guards:** Halium 13 boots with , so  belongs to AppArmor and SELinux  is uninitialized. ,  (both   and   paths), , and  () guard SELinux calls and fall back to UID/comm checks so modules carrying  do not panic the kernel.
3. **Halium vs. Waydroid LXC Isolation:** Two LXC containers share the host kernel ( for Halium HALs and ).  checks  so Halium LXC never intercepts or disables the boot/init hooks needed by Waydroid.
4. **UAPI Alignment ():**  is set to  in  and  defaults to  / , matching **KernelSU-Next Manager v3.4.2** ().

---

## 2. Waydroid Container & Userspace Setup (Sailfish OS)

1. Allow  privilege escalation in :
   - Change  to 
2. Expose loop devices in :
   - Bind-mount , .., and .. -> .. ().
3. Extract  from  on your PC and copy it to  () on the phone (UnZip 6.00 of 20 April 2009, by Debian. Original by Info-ZIP.

Usage: unzip [-Z] [-opts[modifiers]] file[.zip] [list] [-x xlist] [-d exdir]
  Default action is to extract files in list, except those in xlist, to exdir;
  file[.zip] may be a wildcard.  -Z => ZipInfo mode ("unzip -Z" for usage).

  -p  extract files to pipe, no messages     -l  list files (short format)
  -f  freshen existing files, create none    -t  test compressed archive data
  -u  update files, create if necessary      -z  display archive comment only
  -v  list verbosely/show version info       -T  timestamp archive to latest
  -x  exclude files that follow (in xlist)   -d  extract files into exdir
modifiers:
  -n  never overwrite existing files         -q  quiet mode (-qq => quieter)
  -o  overwrite files WITHOUT prompting      -a  auto-convert any text files
  -j  junk paths (do not make directories)   -aa treat ALL files as text
  -U  use escapes for all non-ASCII Unicode  -UU ignore any Unicode fields
  -C  match filenames case-insensitively     -L  make (some) names lowercase
  -X  restore UID/GID info                   -V  retain VMS version numbers
  -K  keep setuid/setgid/tacky permissions   -M  pipe through "more" pager
  -O CHARSET  specify a character encoding for DOS, Windows and OS/2 archives
  -I CHARSET  specify a character encoding for UNIX and other archives

See "unzip -hh" or unzip.txt for more help.  Examples:
  unzip data1 -x joe   => extract all files except joe from zipfile data1.zip
  unzip -p foo | more  => send contents of foo.zip via pipe into program more
  unzip -fo foo ReadMe => quietly replace existing ReadMe if archive file newer is not installed by default on Sailfish OS).
4. **Automatic Module Boot ( Bypass via LXC Host Hook):**
   - Android  () runs with  and kills child  invocations with  (), whereas  from the Sailfish host runs with .
   - Create  to wait for Waydroid attach and pipe , , and (after )  into  via  (redirecting  so background daemons do not block ).
   - Trigger it non-blocking from  () and append to :

         lxc.hook.version = 1
         lxc.hook.start-host = /usr/local/sbin/waydroid-ksu-hook.sh

   - Verified at Waydroid startup with **Zygisk Next 1.5.3** (, ), **FALCON TRICKY** ( / ), and **FALCON INTEGRITY FIX** (). *(If you install modules that overlay  or  files, also install a metamodule such as .)*
5. Install  (), flash the  , restart , start Waydroid, and install .

> **Tip (Sailfish SSH -> Waydroid shell):**  /  on Sailfish drops extra  arguments; pipe commands over  instead:
> 

---

## 3. Using This on UBports (Ubuntu Touch )

**Yes — it works on UBports () too**, since both ports use the same  kernel,  cmdline, and Halium 13 Waydroid LXC layout:

1. In , set  and rebuild with  so  and  are included in the Ubuntu Touch rootfs.
2. Apply the same Waydroid LXC edits (,  bind-mounts, and the  boot hook) and copy  to .
