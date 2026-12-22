---
title: Build system
slug: cpu-software/build-system
docTags: 
createdAt: Sun Apr 26 2026 18:22:16 GMT+0000 (Coordinated Universal Time)
updatedAt: Tue Apr 28 2026 13:18:55 GMT+0000 (Coordinated Universal Time)
---

A build system is a framework for producing full OS disk images for various supported hardware platforms. It consists of build scripts and several GitHub repositories containing OS components such as the bootloader, Linux kernel, patches, packages, and more. The output of the build system is a disk image file that can be written to a microSD card or flashed directly to a device's internal flash memory via USB using Rockchip’s built-in MaskROM mode.

Disk images include two Linux kernels (Mainline kernel 7.0 and BSP kernel 6.1), between which you can switch from the terminal or via the U-Boot menu.

You can either download a prebuilt OS image from our [public build server](#public-build-server) or [build your own image locally](How-to-build-linux-image.md).

***

## OS disk image build flow

The OS images are built using scripts from the [flipperone-linux-build-scripts](https://github.com/flipperdevices/flipperone-linux-build-scripts) repository. These scripts fetch sources from multiple additional repositories, compile the code, and assemble the resulting artifacts into full disk images for all supported boards.

![OS disk image build flow diagram](/files/pics/os-disk-image-build-flow.jpg "OS disk image build flow")

The build system flow consists of steps required for building a full disk image from scratch:

::::WorkflowBlock
:::WorkflowBlockItem
**Build the U-Boot bootloader image.** It includes Rockchip RK3576 binaries, trusted firmware for ARM, and open-source upstream U-Boot sources. Each supported board needs a separate U-Boot image.
:::

:::WorkflowBlockItem
**Get & compile the Mainline Linux kernel.** We use the latest release (7.0.0 as of now) fork sources from Linus Torvalds with some of our patches not yet in mainline.
:::

:::WorkflowBlockItem
**Get & compile the BSP Linux kernel.** This kernel (6.1.118 for now) includes Rockchip's kernel sources, the DTS (device tree source) file for each supported board, and our patches for the BSP kernel.
:::

:::WorkflowBlockItem
**Build the full disk images.** It uses debos to build the image that includes all of the above, and drops in some extra testing scripts (temperature monitoring and tests for power consumption, CPU, GPU, network, and disk I/O performance).
:::
::::

The Flipper OS image files are stored in the `out/images` directory.

***

## OS image file naming

![OS image filename structure](/files/pics/os-image-file-name.svg "OS image file name structure")

The OS image filename consists of several parts. Let’s break down `debian-512-nanopi-m5-2407.img.zst`:

- **debian** — indicates that the image is based on the Debian Linux distribution.
- **512** — the sector size in bytes. Images are built only for 512-byte sectors (SD card and eMMC).
- **nanopi-m5** — the target name of the board for which the image is built. A list of supported target names can be found on the [Supported Boards](Supported-boards.md) page.
- **2407** — the build ID. It consists of a sequential build number and an optional textual label, such as `test-dp`, `test-interconnect`, etc.

To install Flipper OS on UFS storage, use the [Flipper OS Installer](How-to-install-linux-image.md#install-os-using-flipper-os-installer).

Each disk image is accompanied by a `.bmap` file that contains a map of the used data blocks. Using the `.img.zst` image together with the `.bmap` file speeds up the flashing process by skipping unused blocks.

:::hint{type="info"}
Two special target names aren't on the [Supported boards](Supported-boards.md) page:

- **generic** — for RK3576 boards not yet supported by upstream U-Boot. Only SD card, eMMC, and serial console work.
- **nobootloader** — no U-Boot included. For boards that already have a bootloader with BLS and Btrfs support.
:::

***

## Public build server

The official OS build server web interface is available at [https://linux-images.flipp.dev/](https://linux-images.flipp.dev/). We use **Buildbot** as our continuous integration (CI) framework to automate the build process. This web interface allows you to monitor the status of OS image builds.

![OS buildbot](/files/pics/os-buildbot.png "BuildBot web interface")

The images produced by each build are uploaded to a public web server, where they can be downloaded: [https://dl-linux-images.flipp.dev/full-img/](https://dl-linux-images.flipp.dev/full-img/).

![OS build list](/files/pics/os-build-list.png "Web server interface with build list")

Each build is stored in a separate directory, where the directory name matches the build ID.

By default, Buildbot monitors each of the Git repositories labeled with a ⚡ icon on the image build diagram for any changes (by polling them every 5 minutes), and rebuilds any components affected by a change.
