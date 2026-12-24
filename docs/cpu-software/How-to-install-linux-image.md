---
title: How to install a Linux image
slug: cpu-software/how-to-install-linux-image
---

Flipper OS can be installed on many Rockchip RK3576-based boards, including commercially available ones (see the [Supported Boards](Supported-boards.md) page).

There are two ways to install Flipper OS:

- [Using Flipper OS Installer](#install-os-using-flipper-os-installer) — a tool that runs on the device and installs Flipper OS to its storage. You control it from a web interface on your PC over USB.
- [By writing an OS image to a microSD card](#write-an-os-image-to-a-microsd-card) using a card reader.

:::hint{type="info"}
**RK3576 boots from storage devices according to the boot priority**
For example, Flipper One uses the following boot order: UFS → SD card → USB. If you need RK3576 to skip booting from UFS, see [How to erase the bootloader on UFS](#how-to-erase-the-bootloader-on-ufs).
:::

***

## Install OS using Flipper OS Installer

You'll need:

* Flipper One or another supported board.
* A Linux (Debian) or macOS PC with internet access.
* A USB cable to connect the board to your PC. The cable type depends on the board's MaskROM USB port, see [Supported Boards](Supported-boards.md).

‎ 

The OS installation process consists of three steps:
1. [Install rockusb on your PC](#step-1-install-rockusb-on-your-pc).
2. [Run Flipper OS Installer on your board](#step-2-run-flipper-os-installer-on-your-board).
3. [Install the OS](#step-3-install-the-os).

‎ 

### Step 1. Install rockusb on your PC

The rockusb tool is required to load the Flipper OS Installer image into the RK3576's RAM using [MaskROM mode](Maskrom-mode.md) of the SoC.

To install rockusb on your PC, follow the instructions for your operating system:

:::::::::::Tabs

::::::::::Tab{title="On Linux (Debian)"}

:::::WorkflowBlock
::::WorkflowBlockItem
Run the command:
`sudo apt update && sudo apt install rockusb`
::::

::::WorkflowBlockItem
Run rockusb to verify that it works:
`rockusb`
::::
:::::

::::::::::

::::::::::Tab{title="On macOS"}
:::::WorkflowBlock
::::WorkflowBlockItem
Install the **Rust compiler** and **Cargo package manager**:
`curl https://sh.rustup.rs -sSf | sh`
::::

::::WorkflowBlockItem
Reopen the terminal.
::::

::::WorkflowBlockItem
Build the **rockusb tool**:
`cargo install --git https://github.com/collabora/rockchiprs.git --example rockusb --features=nusb rockusb`
::::

::::WorkflowBlockItem
Run rockusb to verify that it works:
`rockusb`
::::

:::::

::::::::::

:::::::::::

‎ 

### Step 2. Run Flipper OS Installer on your board

Before you start, find your board on the [Supported Boards](Supported-boards.md) page. You'll need its target name, MaskROM USB port, and the method for switching to MaskROM mode.

:::::WorkflowBlock
:::WorkflowBlockItem
Go to the [installer build artifacts](https://dl-linux-images.flipp.dev/falcon-installer/#sort=mtime.desc&full=1) page and select the latest installer build (the first item in the list).
:::

:::WorkflowBlockItem
Click your board's target name and download `installer-falcon-loader.bin`.
:::

:::WorkflowBlockItem
Connect the board to your PC via its **MaskROM USB port**.
:::

:::WorkflowBlockItem
Put the board into **MaskROM mode**.
:::

:::WorkflowBlockItem
On your PC, list connected devices in MaskROM mode:
`rockusb list`

If no devices are listed, check the USB connection and port, re-enter MaskROM mode, and run the command again.
:::

:::WorkflowBlockItem
To upload and run the Flipper OS Installer on your device, run the command on your PC from the folder containing the Installer image:
`rockusb download-boot installer-falcon-loader.bin`
:::

:::WorkflowBlockItem
Keep the USB cable connected. Wait about 5 seconds for the installer to start. The board will create a virtual network over USB and run the installer's web interface.

On your PC, open [http://192.168.241.1/](http://192.168.241.1/) in a browser. The **FlipperOS Installer** page will appear.
:::

:::::

‎ 

### Step 3. Install the OS

:::hint{type="danger"}
**All data on the selected storage device will be erased during installation!**
:::

Flipper OS is installed from an update bundle: a single archive with the OS, its profiles, and bootloaders. Update bundles are universal and work on all supported boards.

:::::WorkflowBlock
::::WorkflowBlockItem
In a browser on your PC, go to the [Flipper Update Server](https://update.flipper.net.flipp.dev/flipper-one/) website and click a release channel:

* `release` — Stable and tested builds.
* `release-candidate` — Builds ready for final testing before release.
* `nightly` — Latest daily builds.
* `dev` — Builds in active development.
::::

::::WorkflowBlockItem
On the release channel page, click the build you want to install. Builds are sorted by date, with the latest one at the top of the list.
::::

::::WorkflowBlockItem
On the build page, click the `flipperone-update-[Build].tar.zst` file (about 2.2 GiB) to download the update bundle. For example, `flipperone-update-20261224-1ffbad3-nightly-199.tar.zst`.

The browser will save the file to your PC. You'll upload it to the board in the next step.

You don't need to unpack the archive or download any other files from this page.
::::

::::WorkflowBlockItem
Return to the installer's web interface at [http://192.168.241.1/](http://192.168.241.1/) and set the installation options:

::Image[]{src="files/pics/flipper-os-installer-web-ui.png" size="70" position="center" caption="Web interface of Flipper OS Installer"}

* **Target device** — The storage device to install the OS on (usually eMMC/UFS storage or a microSD card). Check the storage type and capacity in the list to select the right one.
* **Profiles** — The [OS profiles](profiles.md) to install. Available options:
  * `all` — All profiles from the bundle (default).
  * `none` — Only the base profile. It is always installed.
  * Comma-separated profile names, for example `Router, TV-Media-Box`.
* **Reprovision UFS if its layout differs from the FlipperOS scheme** — Select this option when installing the OS on UFS storage that has never been used with Flipper OS. **Reprovisioning will erase all data on the UFS storage!**
* **Update bundle** — Click **Choose file** and select the `.tar.zst` file you downloaded to your PC.
::::

::::WorkflowBlockItem
Click **Install** and wait until the bundle is uploaded and installed. Do not disconnect the USB cable or power off the board during this process. You can follow the progress in the log in the installer's web interface.
::::

::::WorkflowBlockItem
When the **Installed** message appears, click **Reboot**. The board will boot into the installed OS, and the installer's web interface will no longer be available.

::Image[]{src="files/pics/flipper-os-installer-web-ui-installed.png" size="70" position="center"}
::::
:::::

:::hint{type="success"}
**The system will boot without a GUI**

By default, Flipper OS boots into the `Basic` profile, which has no desktop environment. If you connect a monitor, you'll see a terminal. To boot into a profile with a GUI, see [How to switch the OS profile](#how-to-switch-the-os-profile).
:::

***

## Write an OS image to a microSD card

:::hint{type="danger"}
**The microSD card will be erased during this process!**
:::

‎ 

To write the OS image on a microSD card:

:::::WorkflowBlock
::::WorkflowBlockItem
[Download](https://dl-linux-images.flipp.dev/full-img/) or [build](How-to-build-linux-image.md) an OS image. Use `debian-512-[Target name]-[Build ID].img.zst`, where `[Target name]` identifies your board. 
See [Supported Boards](Supported-boards.md) for available target names.
::::

::::WorkflowBlockItem
Connect an 8 GB or larger microSD card to your PC using a card reader.
::::

::::WorkflowBlockItem
Download and run [Raspberry Pi Imager](https://www.raspberrypi.com/software/) on your PC.
::::

::::WorkflowBlockItem
Click the **OS** tab. Then click **Use custom**, select the `.zst` OS image and click **NEXT**. 

![](/files/pics/flipper-os-write-os-image-step1.png)
::::

::::WorkflowBlockItem
In the **Storage** tab, select your microSD card in the list and click **NEXT**.

![](/files/pics/flipper-os-write-os-image-step2.png)
::::

::::WorkflowBlockItem
On the **Writing** tab, click **WRITE** and wait until the process finishes.

![](/files/pics/flipper-os-write-os-image-step3.png)
::::

::::WorkflowBlockItem
Insert the microSD card into your board and reboot the board.
::::
:::::

:::hint{type="info"}
**Mind the boot priority**

The RK3576 boots from storage devices according to their boot priority. For example, Flipper One uses the following boot order: UFS → SD card → USB.

If UFS contains a bootable OS, the device will boot from UFS instead of the microSD card. To make the UFS storage unbootable, see [How to erase the bootloader on UFS](#how-to-erase-the-bootloader-on-ufs).
:::

:::hint{type="success"}
**The system will boot without a GUI**

By default, Flipper OS boots into the `Basic` profile, which has no desktop environment. If you connect a monitor, you'll see a terminal. To boot into a profile with a GUI, see [How to switch the OS profile](#how-to-switch-the-os-profile).
:::

***

## How to switch the OS profile

After installation, Flipper OS boots into the `Basic` profile by default. The way to switch to another [OS profile](profiles.md), for example `Desktop-Computer`, depends on your board:

* **Flipper One**: Select the profile in the boot menu using the device's screen and buttons, or use the FlipCTL Remote Control web interface.
* **Other boards**: Use the FlipCTL Remote Control web interface, as described below.

‎ 

To switch the profile in FlipCTL Remote Control:

:::::WorkflowBlock
::::WorkflowBlockItem
Connect the board to your PC via the device's main USB port (USB-C1 on Flipper One).
::::

::::WorkflowBlockItem
On your PC, open [http://10.0.0.1:8899/](http://10.0.0.1:8899/) in a browser. The **FlipCTL Remote Control** page will appear.

::Image[]{src="files/pics/flipctl-remote-control-basic-profile.png" size="80" position="center" caption="FlipCTL Remote Control with the Basic profile running"}

To control the interface, click the buttons on the virtual device or use your PC keyboard. To view the keyboard shortcuts, turn on **Show controls** in the top-left corner.
::::

::::WorkflowBlockItem
Press the :inlineImage[]{src="/files/icons/dpad-ok-button.png"} **Ok** button.
::::

::::WorkflowBlockItem
Go to **Settings → System → OS profiles**.
::::

::::WorkflowBlockItem
Select the profile you want to boot into.
::::
:::::

In the **OS profiles** menu, you can also set the default boot profile, change profile settings, and clone, rename, or delete profiles. Built-in profiles can't be deleted.

***

## How to erase the bootloader on UFS
:::hint{type="warning"}
**This will erase the bootloader from UFS, making it unbootable until it is reflashed**. User data will not be affected.
:::

To erase the bootloader on UFS storage, do the following:

:::::WorkflowBlock
:::WorkflowBlockItem
First, boot your device from UFS storage.
:::

:::WorkflowBlockItem
Run in the terminal:

`sudo blkdiscard /dev/sdb`
`sudo blkdiscard /dev/sdc`
:::

:::WorkflowBlockItem
Reboot the device.
:::
:::::
