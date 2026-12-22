---
title: Rockchip RK3576 mainline support
slug: cpu-software/rk3576-mainlining
docTags: 
---

![RK3576 location on the Flipper One mainboard](/files/pics/flipper_one_rk3576_in_body_outline.png "RK3576 on the Flipper One mainboard")

We use the Rockchip RK3576 system-on-chip for our main application processor, which includes CPU cores (4x ARM Cortex-A72 and 4x ARM Cortex-A53), GPU (ARM Mali-G52 MC3), 6 TOPS NPU, as well as a wide assortment of built-in peripheral interfaces and controllers (storage, network, various I/O, etc.). It also includes a dedicated on-chip low-power MCU (Cortex-M0), which can be configured to control selected peripherals when the main OS is not running (but there are no documented users of it yet, and we don't use it either). Read the full [RK3576 Datasheet](https://cdn.flipper.net/RK3576-Brief-Datasheet-V1.2-20240311.pdf) and [Tech specs](https://docs.flipper.net/one/general/tech-specs#main-cpu-rk3576).

## Why we chose RK3576:
* Performance: comparable to Raspberry Pi 5
* Energy efficiency: \<1W idle, around 4W under heavy load, stated TDP of 10W
* Up-to-date architecture and peripheral standards: UFS storage, Vulkan support, built-in neural engine, modern HDMI/DP display compatibility, etc.
* Existing support in upstream Linux, U-boot, and TF-A at least at some usable level

The support in upstream Linux, U-boot, and TF-A is especially important for us, as we strive to make Flipper One a mainline-first device not tied to vendor BSP software.

## What's that BSP thing about?

BSP, short for Board Support Package, is the traditional way hardware vendors provide software support for their devices in the embedded world. It's usually a tightly coupled set of vendor-specific packages of arbitrarily selected versions (usually outdated by years at the time of release), heavily modified by the vendor in incompatible ways, rarely (if ever) updated, and buildable only in an environment and with the tools the vendor used at the time of shipping.

In short, it's what a silicon vendor would give you to check all the boxes in terms of advertised hardware features, but which condemns you to using old, hastily assembled software of unknown quality, with limited realistic options to support new distros, use new peripheral hardware, etc.

Rockchip also supports their chips by the means of a BSP, which is a multi-gigabyte software download based around Linux 6.1 (over 4 years old at the time of this writing), targeting Debian 12 ("old stable" at the time of this writing), with a number of binary-only parts (specifically, the DDR memory trainer, BL31 and BL32 bootloader stages) and Rockchip-specific incompatible interfaces (for video encoding/decoding, for NPU, etc.).

Rockchip's software stack broadly comprises the following components:

* **Boot ROM** — pre-burned into the SoC itself, non-updatable, runs unconditionally as soon as power is applied to the SoC.

* **Boost binary** — patches up some pointers in SRAM - apparently an in-field bug fix for the boot ROM - and initializes UFS power mode parameters.

* **DDR trainer** — configures the memory controller, sets RAM frequency and timings.

* **U-boot SPL** (heavily modified by Rockchip based on an old version from 2017) — runs early hardware initialization and loads the main system bootloader (U-boot) via BL31+BL32.

* **BL31 (binary only)** — heavily modified version of the ARM Trusted Firmware. Controls CPU+GPU+NPU clocks, low-level power states, etc., keeps running in the highest ARM exception level when the system is booted, and provides callable services for the OS via the SCMI interface.

* **BL32 (binary only)** — heavily modified version of the OP-TEE. Controls "secure world" features, including crypto, device authentication (hardware unique keys, one-time programmable hashes, and cryptographic signatures, etc.) for DRM and verified boot functionality, among other things. Also keeps running when the system is booted and exposes "secure" SCMI calls to the OS and to BL31 services.

* **U-boot** (heavily modified by Rockchip based on an old version from 2017) — finds a Linux kernel on the "main" boot device, loads it along with a DTB and initrd, and boots it.

* **Linux kernel** (heavily modified by Rockchip based on an old 6.1 version from 2022)

* **Debian 12 userspace** (or Android 14)

* Rockchip-specific userspace libraries and drivers (which need Rockchip-patched end user software to be useful)

To complicate matters further, the full BSP is only provided to hardware integrators via closed Rockchip's Gerrit repo, and not to end users. Parts of it contain code that puts limits on distribution.

## Mainline (a.k.a. upstream) software

The key alternative to BSP software (often called downstream) is the mainline Linux ecosystem. Mainline here refers to the fresh Linux kernel versions as released by Linus Torvalds on [kernel.org](https://kernel.org), U-boot versions as released by the U-boot project, etc. Each of the respective "original" projects is referred to as upstream.

Upstream projects have rigorous peer review standards, with poorly written code regularly becoming the subject of colorful remarks by seasoned maintainers who serve as the ultimate gatekeepers. They emphasize maintainability, compatibility across different platforms, stable user interfaces, and thorough testing. This often means that getting new hardware supported upstream takes much more initial effort than cobbling together some piece of patched downstream software.

What mainline support brings as the upside though is substantial:
* Any distribution that ships a recent enough kernel version should work out of the box on Flipper One
* Any new hardware peripherals that have upstream drivers should work out of the box
* Bugs are fixed regularly
* New software features are made available regularly

Mainline ecosystem aligns much better with what we want Flipper One to be: an open device that can be used in an unlimited number of ways with all sorts of hardware attachments and software configurations. In fact, it is virtually impossible to achieve using vendor BSPs. Furthermore, we strongly believe that open collaboration the way upstream projects work is great!

## Current mainlining status

Flipper One is built around open software: the bootloader, mainline Linux support, OS build scripts, Flipper OS components, and RP2350 MCU firmware are developed in public repositories. Openness is a goal, not a finished state. The current RK3576 images still contain closed-source firmware and non-free Debian packages, and some hardware features are not yet enabled with mainline Linux.

The lists below cover the RK3576 CPU side of Flipper One: the boot chain, firmware in the root filesystem, and hardware features that are missing or not yet enabled on Flipper One. The RP2350 MCU firmware is open source and is not part of these lists. User-installed hardware, such as M.2 cellular modems, and firmware that is not part of Flipper OS images are outside the scope.

### Open components

These components are open source and used by default:

- **Early boot boost and loaders:** Flipper builds do not use Rockchip `boost.bin` from [rkbin](https://github.com/flipperdevices/rkbin). Boost is replaced by the open-source [`rk3576-boost.c`](https://github.com/flipperdevices/u-boot/blob/rk3576/arch/arm/mach-rockchip/rk3576/rk3576-boost.c) in the U-Boot fork. Flipper loaders combine upstream U-Boot SPL with a specially packed Linux, initramfs, and TF-A FIT image, booted in Falcon mode over ATF. See [`build-uboot.sh`](https://github.com/flipperdevices/flipperone-linux-build-scripts/blob/dev/build-uboot.sh#L126-L193).
- **TF-A (BL31):** Basic functions work (clock scaling, suspend/resume).
- **U-Boot (SPL and proper):** [flipperdevices/u-boot](https://github.com/flipperdevices/u-boot), a fork of upstream U-Boot. Mainline U-Boot works with a few patches that are still in progress upstream.
- **Linux kernel:** [flipper-linux-kernel](https://github.com/flipperdevices/flipper-linux-kernel), a fork of mainline Linux. Missing mainline features are listed under [Kernel and hardware support gaps](#kernel-and-hardware-support-gaps).
- **Flipper OS and MCU:** [build scripts](https://github.com/flipperdevices/flipperone-linux-build-scripts), [boot menu](https://github.com/flipperdevices/flipperos-boot-menu), [installer](https://github.com/flipperdevices/flipperos-installer) and [installer initramfs](https://github.com/flipperdevices/flipperos-installer-initramfs), userspace tools, and [RP2350 MCU firmware](https://github.com/flipperdevices/flipperone-mcu-firmware).

OP-TEE (BL32) is open source and has upstream RK3576 support in [platform_rk3576.c](https://github.com/OP-TEE/optee_os/blob/master/core/arch/arm/plat-rockchip/platform_rk3576.c). It is not currently used in Flipper builds: HUK, OTP, and crypto are not enabled yet, and including a TEE adds about 0.4 s to the boot time. See [flipperone-linux-build-scripts#57](https://github.com/flipperdevices/flipperone-linux-build-scripts/issues/57).

### Closed components

:::hint{type="warning"}
**Flipper OS images are not blob-free yet.** Every Flipper One image includes closed MediaTek firmware for the onboard Wi-Fi and Bluetooth module and other non-free Debian firmware packages. Closed Rockchip binaries are limited to the Boot ROM in silicon, the DDR init blob, and the optional vendor BL31 build.
:::

<table isTableHeaderOn="true" columnWidths="170,490">
  <tr>
    <td><p><strong>Component</strong></p></td>
    <td><p><strong>Status</strong></p></td>
  </tr>
  <tr>
    <td><p>RK3576 Boot ROM</p></td>
    <td><p>Closed and non-updatable. It runs first and loads the early bootloader from storage or enters MaskROM mode. See <a href="../hardware/RK3576-Boot-ROM.md">RK3576 boot ROM</a>.</p></td>
  </tr>
  <tr>
    <td><p>DDR init (ddr.bin)</p></td>
    <td><p>Closed binary from <a href="https://github.com/flipperdevices/rkbin">rkbin</a>, used as the external TPL by U-Boot SPL. It initializes the DDR memory controller and runs RAM training. Required in every image; no open replacement exists. Tracked in <a href="https://github.com/flipperdevices/flipperone-linux-build-scripts/issues/56">flipperone-linux-build-scripts#56</a>.</p></td>
  </tr>
  <tr>
    <td><p>Rockchip BL31 (optional)</p></td>
    <td><p>Closed binary from <a href="https://github.com/flipperdevices/rkbin">rkbin</a>, used only when building with USE_BL31=vendor. Default builds use open-source TF-A.</p></td>
  </tr>
  <tr>
    <td><p>MediaTek MT7921AUN Wi-Fi and Bluetooth</p></td>
    <td><p>Closed firmware from the Debian firmware-mediatek package, required for the onboard Wi-Fi 6E and Bluetooth 5.2 module. The open-source mt7921u and btusb drivers load it; no open firmware exists.</p></td>
  </tr>
  <tr>
    <td><p>Other non-free Debian firmware packages</p></td>
    <td><p>The firmware-misc-nonfree, firmware-realtek, and bluez-firmware packages are installed in every image. They provide firmware for additional hardware, such as Arm Mali CSF GPUs, Rockchip DisplayPort controllers, and Realtek and Broadcom network and Bluetooth devices.</p></td>
  </tr>
  <tr>
    <td><p>Non-free Debian components</p></td>
    <td><p><a href="https://github.com/flipperdevices/flipperone-linux-build-scripts/blob/dev/debian-rk3576-ospack.yaml">debian-rk3576-ospack.yaml</a> enables contrib, non-free, and non-free-firmware, so the root filesystem is not limited to free software.</p></td>
  </tr>
</table>

:::hint{type="warning"}
**Do not use Rockchip's MaskROM USB loader on Flipper One.** It is not part of the Flipper boot flow. Connecting with it can overwrite the Flipper UFS provisioning scheme without confirmation, and recovery requires re-running the open-source [Flipper OS installer](https://github.com/flipperdevices/flipperos-installer) from its [initramfs](https://github.com/flipperdevices/flipperos-installer-initramfs).
:::

Shared images also include Broadcom Wi-Fi/Bluetooth firmware and a BSP kernel 6.1 for other RK3576 boards; neither is used on Flipper One, and all Flipper One development is based on mainline.

### Kernel and hardware support gaps

The default mainline kernel supports many RK3576 hardware blocks, but some features are still missing or not fully enabled on Flipper One.

<table isTableHeaderOn="true" columnWidths="170,490">
  <tr>
    <td><p><strong>Feature</strong></p></td>
    <td><p><strong>Status</strong></p></td>
  </tr>
  <tr>
    <td><p>NPU (6 TOPS)</p></td>
    <td><p>Not supported for RK3576 in mainline Linux and Mesa yet. Basic Rocket and Teflon support exists for RK3588 and needs porting to RK3576. Tracked in <a href="https://github.com/flipperdevices/flipperone-linux-build-scripts/issues/55">flipperone-linux-build-scripts#55</a>.</p></td>
  </tr>
  <tr>
    <td><p>Hardware video decoding</p></td>
    <td><p>Supported in mainline Linux and enabled in Flipper images (H.264 and H.265 codecs). FFmpeg needs unmerged patches for V4L2 requests API support; Flipper builds apply them, but they are not in upstream FFmpeg yet. Tracked in <a href="https://github.com/flipperdevices/flipperone-linux-build-scripts/issues/13">flipperone-linux-build-scripts#13</a>.</p></td>
  </tr>
  <tr>
    <td><p>Hardware video encoding</p></td>
    <td><p>Not supported in mainline.</p></td>
  </tr>
  <tr>
    <td><p>CSI camera</p></td>
    <td><p>Supported in mainline Linux, but not yet enabled for the Flipper One, as that part of the board is still being refined.</p></td>
  </tr>
  <tr>
    <td><p>PCIe suspend</p></td>
    <td><p>Supported in mainline Linux. S0 power rails are not yet disabled by the PMIC at suspend, which needs further work.</p></td>
  </tr>
  <tr>
    <td><p>Other niche peripherals</p></td>
    <td><p>Some peripherals still need mainline work. See the <a href="https://gitlab.collabora.com/hardware-enablement/rockchip-3588/notes-for-rockchip-3576/-/blob/main/mainline-status.md">Collabora RK3576 mainline status tracker</a> for the per-block breakdown.</p></td>
  </tr>
</table>

# How to contribute

Our main goal is to build a truly open hardware platform with full mainline support. We invite anyone in the community who cares about this to get involved.

You can contribute at any level, from submitting code to advocacy with vendors.

1. Read about our [CPU Software sub-project](https://docs.flipper.net/one/cpu-software/about) and how development is organized on our side.

2. Take a look at the current [Open Tasks](https://docs.flipper.net/one/open-tasks) — you may be able to help with specific issues in Flipper One development.

3. Explore [Collabora's kernel repository](https://gitlab.collabora.com/hardware-enablement/rockchip-3588/linux), where mainlining work for the RK3588 and RK3576 is ongoing.

4. Send your kernel and U-Boot changes upstream, as described in [Sending kernel and U-Boot patches](#sending-kernel-and-u-boot-patches) below.

## Sending kernel and U-Boot patches

For the Linux kernel and U-Boot, we prefer that you send patches directly to the upstream mailing lists instead of opening a pull request in our forks. Our goal is for Flipper One to work on unpatched kernels from kernel.org, so we don't carry changes that can't go upstream. Once your patch is on the list, we may also apply it to our [kernel](https://github.com/flipperdevices/flipper-linux-kernel) and [U-Boot](https://github.com/flipperdevices/u-boot) trees.

### Before you send

- **Test on real hardware.** Run your change on Flipper One or a [supported RK3576 board](Supported-boards.md). Untested patches are not accepted. To build a Flipper OS image with your kernel or U-Boot tree, see [Build system](Build-system.md), and run the build scripts with `KEEP_SRC=yes`: by default, they delete the source tree and clone it again.
- **Have a real reason for the change.** A good way to find one is to use an RK3576 board for your own workloads and fix what doesn't work well. A real use case also helps you convince upstream maintainers.
- **Want to discuss it first?** Open an issue in our [kernel](https://github.com/flipperdevices/flipper-linux-kernel/issues) or [U-Boot](https://github.com/flipperdevices/u-boot/issues) repository.

### Follow the upstream rules

Each project has its own rules, and maintainers expect you to follow them:

- Linux: [Submitting patches](https://docs.kernel.org/process/submitting-patches.html). For device tree changes, also read [Submitting devicetree binding patches](https://docs.kernel.org/devicetree/bindings/submitting-patches.html). Bindings are separate from the device trees: if you change a device tree structurally, update its binding first, in a separate patch. If you change a binding, check it with `make dt_binding_check`. Device trees must pass validation against the binding schema: `make CHECK_DTBS=y rockchip/rk3576-<board>.dtb` checks one board, while `make dtbs_check` checks every device tree in the kernel and takes a long time.
- U-Boot: [Development process](https://docs.u-boot.org/en/latest/develop/process.html) and [Sending patches](https://docs.u-boot.org/en/latest/develop/sending_patches.html).

A few rules that are easy to miss:

- Sign off every commit with `git commit -s`. The `Signed-off-by` line is a legal statement (see the [Developer's Certificate of Origin](https://docs.kernel.org/process/submitting-patches.html#sign-your-work-the-developer-s-certificate-of-origin)), so it needs a known identity. For most people this means their full name. A GitHub nickname alone is not enough.
- Split your work into logically self-contained commits, one change per commit. Each commit must build, run and pass the relevant tests on its own, so it is easy to review. For a series, add a cover letter that explains the whole series.
- Keep commit messages and code comments short and to the point. Explain why the change is needed, not how the code works line by line. Senior kernel maintainers read these texts, and their time is very limited.

### Send the patches

1. Use [b4](https://b4.docs.kernel.org/en/latest/contributor/overview.html) to prepare and send your patches. It is made for the kernel and U-Boot workflow, sends your commits as plain-text emails in the format maintainers expect, and saves you from many common submission mistakes. `b4 prep --auto-to-cc` fills in the recipients for you, and `b4 prep --check` runs `scripts/checkpatch.pl` on every commit in the series.
2. If your patch is relevant to Flipper One or one of our supported boards, you can add Alexey Charkov (alchark@flipper.net) to Cc. This is optional, as he follows the linux-rockchip and U-Boot mailing lists anyway.

### After sending

- Answer review comments on the mailing list, then send a new version (v2, v3, and so on) that lists what changed.
- Don't rush new versions. Give reviewers time: wait at least 24 hours between submissions, and better 3 working days. If you feel you need to send a new version faster than that, the previous one was probably sent too early.
- Maintainers rarely look at new patches during the merge window, the two weeks after each Linux release. If there is no reply after it closes, a short and polite reminder is fine.
- If you also opened an issue in our repositories, post a link to your patch there.
