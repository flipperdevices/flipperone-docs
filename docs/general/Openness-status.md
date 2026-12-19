---
title: Openness status
slug: general/openness-status
docTags:
createdAt: Thu Dec 17 2026 12:00:00 GMT+0000 (Coordinated Universal Time)
updatedAt: Thu Dec 17 2026 12:00:00 GMT+0000 (Coordinated Universal Time)
---

Flipper One is built around open software: the bootloader, mainline Linux support, OS build scripts, Flipper OS components, and RP2350 MCU firmware are developed in public repositories. Openness is a goal, not a finished state. The current RK3576 images still contain closed-source components and rely on vendor code for some hardware features.

This page lists the known closed components, the status of each one, and where its work is tracked. It covers the RK3576 CPU side of Flipper One: the boot chain, firmware in the root filesystem, and hardware features that mainline Linux does not support yet. The RP2350 MCU firmware is open source and is not part of this list. User-installed hardware, such as M.2 cellular modems, and firmware that is not part of Flipper OS images are outside the scope of this page.

:::hint{type="warning"}
**Flipper OS images are not blob-free yet.** Every image includes closed Rockchip binaries for early boot and closed MediaTek firmware for Wi-Fi and Bluetooth.
:::

## Closed components

| Category | Component | Status | Tracking |
| --- | --- | --- | --- |
| Boot chain | RK3576 Boot ROM | Closed and non-updatable. It runs first and loads the early bootloader from storage or enters MaskROM mode. See [RK3576 boot ROM](../hardware/RK3576-Boot-ROM.md). | None (fixed in silicon) |
| Boot chain | Boost (`boost.bin`) | Closed binary from [Rockchip rkbin](https://github.com/flipperdevices/rkbin). Patches the Boot ROM code in SRAM and sets UFS power parameters. Included in the RKNS image and the loader; required to boot from SD cards. | No dedicated issue |
| Boot chain | DDR init (`ddr.bin`) | Closed binary from [Rockchip rkbin](https://github.com/flipperdevices/rkbin). Initializes the DDR memory controller and runs RAM training. Required in every image; no open replacement exists. | [flipperone-linux-build-scripts#56](https://github.com/flipperdevices/flipperone-linux-build-scripts/issues/56) |
| Boot chain | MaskROM USB loader (`rk3576_loader*.bin`) | Prebuilt loader generated from Rockchip `boost`, `ddr`, `usbplug`, and `spl` binaries in [rkbin](https://github.com/flipperdevices/rkbin). Used for MaskROM USB flashing and recovery. | No dedicated issue |
| Boot chain | Rockchip BL31 (optional) | Closed binary from [rkbin](https://github.com/flipperdevices/rkbin), used only when building with `USE_BL31=vendor`. Default builds use open-source TF-A. | No dedicated issue |
| Boot chain | OP-TEE (BL32) | No RK3576 support upstream. Rockchip’s BL32 is a closed binary, and default images do not include a TEE (`USE_TEE=no`). | [flipperone-linux-build-scripts#57](https://github.com/flipperdevices/flipperone-linux-build-scripts/issues/57) |
| Firmware | MediaTek MT7921AUN Wi-Fi and Bluetooth | Closed firmware from the Debian `firmware-mediatek` package, required for the onboard Wi-Fi 6E and Bluetooth 5.2 module. The open-source `mt7921u` and `btusb` drivers load it; no open firmware exists. | No dedicated issue |
| Firmware | Other non-free firmware packages | Closed Debian packages `firmware-misc-nonfree`, `firmware-realtek`, and `bluez-firmware` are installed in every image. They cover additional hardware, including Arm Mali GPU and Rockchip DisplayPort firmware, Realtek network and Bluetooth devices, and Broadcom Bluetooth devices. | No dedicated issue |
| Firmware | Broadcom Wi-Fi/Bluetooth firmware | Closed Broadcom firmware for BCM43752/AP6275S modules from `overlays/firmware` in [flipperone-linux-build-scripts](https://github.com/flipperdevices/flipperone-linux-build-scripts), copied into every root filesystem for boards with Broadcom modules. | No dedicated issue |
| Root filesystem | Non-free Debian components | [debian-rk3576-ospack.yaml](https://github.com/flipperdevices/flipperone-linux-build-scripts/blob/dev/debian-rk3576-ospack.yaml) enables `contrib`, `non-free`, and `non-free-firmware`, so the root filesystem is not limited to free software. | No dedicated issue |

## Open components

These components are open source and used by default:

- **TF-A (BL31):** basic functions work (clock scaling, suspend/resume). See [RK3576 mainline support](../cpu-software/rk3576-mainlining.md).
- **U-Boot (SPL and proper):** [flipperdevices/u-boot](https://github.com/flipperdevices/u-boot), a fork of upstream U-Boot. Mainline U-Boot works with a few patches that are still in progress upstream.
- **Linux kernel:** [flipper-linux-kernel](https://github.com/flipperdevices/flipper-linux-kernel), a fork of mainline Linux. Missing mainline features are listed below.
- **Flipper OS and MCU:** build scripts, boot menu, installer, userspace tools, and [RP2350 MCU firmware](https://github.com/flipperdevices/flipperone-mcu-firmware).

## Kernel features not in mainline

The default mainline kernel does not yet support every RK3576 hardware block. Images also include a BSP kernel 6.1, which you can switch to from the terminal or the U-Boot menu. See [Build system](../cpu-software/Build-system.md) for details.

| Feature | Mainline status | Tracking |
| --- | --- | --- |
| NPU (6 TOPS) | Not supported for RK3576 in mainline Linux and Mesa yet. Basic Rocket and Teflon support exists for RK3588 and needs porting to RK3576. | [flipperone-linux-build-scripts#55](https://github.com/flipperdevices/flipperone-linux-build-scripts/issues/55) |
| Hardware video decoding | Not supported in mainline. Hardware decoding currently requires the BSP kernel and Rockchip’s MPP stack, so high-resolution playback is glitchy with the mainline kernel. | [flipperone-linux-build-scripts#13](https://github.com/flipperdevices/flipperone-linux-build-scripts/issues/13) |
| Hardware video encoding | Not supported in mainline. | No dedicated issue; see [RK3576 mainline support](../cpu-software/rk3576-mainlining.md) |
| CSI camera | Not supported in mainline. | No dedicated issue |
| PCIe suspend | Not supported in mainline. | No dedicated issue |
| Other niche peripherals | Some peripherals still need mainline work. See the [Collabora RK3576 mainline status tracker](https://gitlab.collabora.com/hardware-enablement/rockchip-3588/notes-for-rockchip-3576/-/blob/main/mainline-status.md) for the per-block breakdown. | No single issue |

## Related pages

- [Rockchip RK3576 mainline support](../cpu-software/rk3576-mainlining.md)
- [Build system](../cpu-software/Build-system.md)
- [RK3576 boot flow](../hardware/RK3576-Boot-flow.md)
- [RK3576 boot ROM](../hardware/RK3576-Boot-ROM.md)
