---
title: JTAG debugging
slug: hardware/jtag
docTags: 
---

The JTAG port gives you low-level control of the Flipper One CPU (RK3576) from your computer. You can stop the CPU cores, read their registers and memory, and see what the kernel is doing even when the serial console is silent.

The port has no connector of its own. It shares pins with the microSD card slot, so you reach it with a small adapter shaped like a microSD card.

:::hint{type="info"}
This page is about the CPU. To debug the MCU (RP2350), use the [Flipper One Debug Probe](/hardware/Debug-probe.md).
:::

## What you need

- Flipper One running Linux
- [Flipper One JTAG adapter](https://flipper.365.altium.com/designs/EBD8E33A-5DF6-4865-B62F-057A21428890#design)
- USB debug adapter based on the FT2232HL chip. This guide uses the [FT2232HL Board V3.6](https://github.com/arm8686/FT2232HL-Board)
- Three jumper wires
- Computer with OpenOCD. This guide uses macOS

## How the JTAG port works

### JTAG or SWD

Rockchip calls this port JTAG, and its pins are named `jtag_tck` and `jtag_tms`. In practice, it works as Serial Wire Debug (SWD), a two-wire interface from Arm:

- **SWCLK** — clock, driven by the debug adapter
- **SWDIO** — data, sent in both directions over one wire

Classic four-wire JTAG needs two more signals, TDI and TDO. The RK3576 doesn’t have them on these pins.

### Pins shared with the microSD slot

Two microSD data lines double as the debug port:

| microSD contact | microSD signal | RK3576 pin | Debug signal |
| --- | --- | --- | --- |
| 1 | DAT2 | `GPIO2_A2` | SWCLK |
| 2 | DAT3 | `GPIO2_A3` | SWDIO |

Each pin can do only one job at a time. While it works as a debug pin, the slot can’t read microSD cards.

### How the pins switch

The RK3576 can switch these pins on its own. When the `force_jtag` bit is set and no card is detected, they become debug pins. When a card is inserted, they go back to the microSD controller.

In [MaskROM mode](/cpu-software/Maskrom-mode.md), the debug port is open by itself, because nothing has changed these settings since the CPU reset. During a normal boot, both U-Boot and the Linux kernel clear `force_jtag`, which closes the port. To use it under Linux, we [switch the pins by hand](./#step-3-open-the-debug-port).

## JTAG adapter

The adapter is a small board that brings the microSD contacts out to a 4-pin header. You can view its schematic, PCB layout, and 3D model in the [JTAG adapter project on Altium 365](https://flipper.365.altium.com/designs/EBD8E33A-5DF6-4865-B62F-057A21428890#design).

![JTAG adapter for the microSD slot. The dashed area is the cutout](/files/pics/jtag-adapter-cutout.png "JTAG adapter for the microSD slot. The dashed area is the cutout")

| Header pin | Label | Connected to |
| --- | --- | --- |
| 1 | VDD_3V3/1V8 | Voltage output from the slot |
| 2 | D3 - SWDIO / TMS | DAT3 |
| 3 | D2 - SWCLK / TCK | DAT2 |
| 4 | GND | Ground |

### What the cutout is for

A microSD slot has a small card-detect switch. A regular card presses it when fully inserted, which tells the system that a card is present.

The JTAG adapter must stay invisible to that switch. If the switch is pressed:

- In automatic mode, the RK3576 takes the pins away from the debug port
- Linux sees a card and tries to talk to it over the same pins

That’s why one corner of the adapter is missing. The board slides in and touches the contacts, but there’s nothing in the place where a card would press the switch.

:::hint{type="warning"}
A regular microSD breakout board has no cutout and presses the switch, so it isn’t suitable for this port.
:::

### VDD pin and SB1 jumper

The VDD pin is an **output**. Some debug adapters use it to learn the voltage of the target. The SB1 solder jumper selects what they see:

- **3.3 V** directly from the slot — default
- **1.8 V** from the regulator on the adapter

SB1 changes only the VDD pin. It doesn’t change the voltage on SWDIO and SWCLK, which is always 3.3 V.

![JTAG adapter schematic](/files/pics/jtag-adapter-schematic.png "JTAG adapter schematic")

## Connect the hardware

The microSD data pins on Flipper One use 3.3 V signals, the same as the FT2232HL board, so you can connect them directly.

:::::WorkflowBlock
:::WorkflowBlockItem
Turn off Flipper One and insert the JTAG adapter into the microSD slot.
:::

:::WorkflowBlockItem
Disconnect the FT2232HL board from USB.
:::

:::WorkflowBlockItem
Put the **J6** jumper cap on both J6 pins. SWDIO uses one wire for both directions, but the FT2232HL has separate pins for sending and receiving. J6 joins them through an 820 Ω resistor.
:::

:::WorkflowBlockItem
Connect the wires in this order:

| JTAG adapter | CN4 pin on the FT2232HL board |
| --- | --- |
| GND | 4 |
| D2 - SWCLK | 9 |
| D3 - SWDIO | 5 |
| VDD | Not connected |
:::

:::WorkflowBlockItem
Turn on Flipper One, wait until Linux boots, and connect the FT2232HL board to your computer via USB.
:::
:::::

![CN4 connector and J6 jumper. In this photo, the J6 cap is on one pin only: move it one pin to the left](/files/pics/jtag-ft2232hl-cn4.jpg "CN4 connector and J6 jumper. In this photo, the J6 cap is on one pin only: move it one pin to the left")

:::hint{type="info"}
Don’t use CN4 pin 7 (TMS). It’s the usual place for SWDIO, but OpenOCD doesn’t use it with FT2232HL chips.
:::

:::hint{type="warning"}
Always disconnect the FT2232HL board from USB **before** you turn off or suspend Flipper One. The microSD pins can lose power in these states. We left the board connected while rebooting into MaskROM mode many times, and both test devices kept working.
:::

## Set up the software

### Step 1. Install OpenOCD on macOS

[OpenOCD](https://openocd.org) connects debug adapters to CPUs. RK3576 support was [added to OpenOCD in October 2026](https://review.openocd.org/c/openocd/+/9567) and isn’t part of release 0.12.0, so you need the development version. [Homebrew](https://brew.sh) builds it from source.

:::::WorkflowBlock
:::WorkflowBlockItem
Install the Xcode Command Line Tools, if you don’t have them yet:

```bash
xcode-select --install
```
:::

:::WorkflowBlockItem
Install [Homebrew](https://brew.sh), if you don’t have it yet.
:::

:::WorkflowBlockItem
If you already have the release version of OpenOCD, remove it:

```bash
brew uninstall open-ocd
```
:::

:::WorkflowBlockItem
Install the development version:

```bash
brew install --HEAD open-ocd
```
:::

:::WorkflowBlockItem
Check the version. It should contain `+dev`, for example `0.12.0+dev-03000-g3afb6b912`:

```bash
openocd --version
```
:::

:::WorkflowBlockItem
Check that this version supports the RK3576. The command should print the path to the file:

```bash
ls "$(brew --prefix)/share/openocd/scripts/target/rockchip/rk3576.cfg"
```
:::

:::WorkflowBlockItem
With the FT2232HL board connected to your Mac, check that macOS sees it. You don’t need to install a driver. The command should list two ports, one for each channel of the chip:

```bash
ls /dev/cu.usbserial-*
```
:::
:::::

To update OpenOCD later, run `brew upgrade --fetch-HEAD open-ocd`.

### Step 2. Create the config file

Save this as `f1-ft2232h.cfg`:

```tcl
adapter driver ftdi
adapter usb vid_pid 0x0403 0x6010

# CN4 is connected to channel B
ftdi channel 1

ftdi layout_init 0x0000 0x000b
ftdi layout_signal SWD_EN -data 0
# Release SWDIO while the CPU is answering
ftdi layout_signal SWDIO_OE -data 0

transport select swd
source [find target/rockchip/rk3576.cfg]

# Low speed for jumper wires
adapter speed 1000
```

### Step 3. Open the debug port

Run these commands **on Flipper One**. Both settings last until the next reboot.

Switch the two microSD pins to the debug port:

```bash
sudo busybox devmem 0x26044040 32 0xff009900
```

Keep idle CPU cores powered. Linux turns them off to save energy, and OpenOCD can’t talk to a core that is off:

```bash
echo 1 | sudo tee /sys/devices/system/cpu/cpu*/cpuidle/state1/disable
```

### Step 4. Connect to the CPU

Run on your computer:

```bash
openocd -f f1-ft2232h.cfg
```

If everything works, you’ll see these lines:

```
Info : SWD DPIDR 0x2ba01477 DPv1
Info : rk3576.lcore0: hardware has 6 breakpoints, 4 watchpoints
Info : [rk3576.lcore0] Examination succeed
```

On macOS, OpenOCD also shows the `libusb_detach_kernel_driver() failed` warning. You can ignore it. To stop OpenOCD, press **Ctrl+C**.

## Stop and resume the CPU

Leave OpenOCD running and open its console in another terminal:

```bash
nc localhost 4444
```

Then stop core 0, read its program counter, and let it continue:

```
halt
reg pc
resume
```

OpenOCD prepares only core 0 at startup. To add another core, run `arp_examine` for it, for example:

```
rk3576.lcore1 arp_examine
```

The Cortex-A53 cores are `lcore0`-`lcore3`, and the Cortex-A72 cores are `bcore4`-`bcore7`. After that, `halt` and `resume` work on all added cores together.

:::hint{type="warning"}
Linux doesn’t run on a stopped core. In our tests, it kept working after all eight cores were stopped for 0.3 seconds. We haven’t tested longer stops: they may freeze or reboot the device.
:::

## Debug in MaskROM mode

In MaskROM mode, you can stop the CPU before any of your code runs. This lets you debug the earliest boot stages, such as the DDR trainer.

You don’t need the `devmem` and CPU idle commands here: the port is already open. Only core 0 is running, so use a config with just this core. Save it as `f1-maskrom-core0.cfg`:

```tcl
adapter driver ftdi
adapter usb vid_pid 0x0403 0x6010
ftdi channel 1
ftdi layout_init 0x0000 0x000b
ftdi layout_signal SWD_EN -data 0
ftdi layout_signal SWDIO_OE -data 0

transport select swd
adapter speed 1000

swd newdap rk cpu -expected-id 0x2ba01477
dap create rk.dap -tap rk.cpu
target create rk.apb mem_ap -dap rk.dap -ap-num 0
cti create cti0 -dap rk.dap -baseaddr 0x81018000 -ap-num 0
target create core0 aarch64 -dap rk.dap -coreid 0 -cti cti0 -dbgbase 0x81010000
targets core0
```

To stop at the first instruction of the DDR trainer:

:::::WorkflowBlock
:::WorkflowBlockItem
Put Flipper One into [MaskROM mode](/cpu-software/Maskrom-mode.md) and run `openocd -f f1-maskrom-core0.cfg`.
:::

:::WorkflowBlockItem
In the OpenOCD console, stop the core, set a hardware breakpoint at the address where the trainer is loaded, and let the core continue:

```
halt
bp 0x3ff81000 4 hw
resume
```
:::

:::WorkflowBlockItem
Upload the loader, for example with `rkdeveloptool db`. The core stops at the breakpoint, and the upload waits until you resume it.
:::

:::WorkflowBlockItem
Remove the breakpoint before stepping, otherwise the core stays on the same instruction:

```
rbp 0x3ff81000
step
```
:::
:::::

The port closes when U-Boot or Linux starts, so OpenOCD loses the connection at that point.

## Troubleshooting

| Problem | What to check |
| --- | --- |
| `Error connecting DP: cannot read IDR` | Run the `devmem` command again after every reboot. Check the wires and the J6 jumper |
| `Examination failed` | Turn off CPU idle as described in [Step 3](./#step-3-open-the-debug-port) |
| OpenOCD can’t find the adapter | Check the USB cable. The board should have USB ID `0403:6010` |
| `Can't find target/rockchip/rk3576.cfg` | You have the release version of OpenOCD. Install the development version as described in [Step 1](./#step-1-install-openocd-on-macos) |
| microSD card isn’t detected | Remove the JTAG adapter and reboot Flipper One |

## What we haven’t tested yet

This guide was tested on macOS 27.3 (Apple silicon) with Flipper One rev. F0B1C2 and F0B0C1, under Linux (7.4.0-rc6 and 7.4.0) and in MaskROM mode. Hardware breakpoints and step-by-step execution work in MaskROM mode.

We haven’t tried GDB, breakpoints under Linux, or debugging U-Boot yet.
