---
title: How to debug firmware
slug: mcu-firmware/how-to-debug-firmware
docTags:
createdAt: Tue Dec 22 2026 10:30:00 GMT+0000 (Coordinated Universal Time)
updatedAt: Tue Dec 22 2026 10:30:00 GMT+0000 (Coordinated Universal Time)
---

This page explains how to debug the MCU firmware from Visual Studio Code with the Flipper One Debug Probe. You can pause the firmware, step through the source code, inspect variables, read the log, and see each FreeRTOS task as a thread.

The MCU firmware repository contains the complete VS Code setup in the `vscode_template` folder, including the FreeRTOS debug configurations. The repository documentation is the source of truth for this setup: [VSCode.md](https://github.com/flipperdevices/flipperone-mcu-firmware/blob/dev/docs/VSCode.md) and [Debugging.md](https://github.com/flipperdevices/flipperone-mcu-firmware/blob/dev/docs/Debugging.md).

:::hint{type="info"}
You don’t need a separate FreeRTOS plugin. The Cortex-Debug extension supports FreeRTOS thread awareness, and the template enables it with `"rtos": "FreeRTOS"` in the `Debug (FreeRTOS)` configurations.
:::

## What you need

- Flipper One connected to the Debug Probe with the ribbon cable, and the Debug Probe connected to your computer over USB. See [Debug Probe](../hardware/Debug-probe.md)
- The MCU firmware repository with submodules:

  ```bash
  git clone --recursive https://github.com/flipperdevices/flipperone-mcu-firmware
  ```

- [Visual Studio Code](https://code.visualstudio.com/)
- The MCU firmware toolchain

## Install the toolchain

The repository uses one pinned toolchain with Arm GCC, the Pico SDK, OpenOCD, CMake, Ninja, clangd, and Python. The `fbtenv` script downloads the toolchain and links it into the repository.

Open a terminal at the repository root and run the command for your shell:

- bash, zsh: `source scripts/toolchain/fbtenv.sh`
- PowerShell: `. .\scripts\toolchain\fbtenv.ps1`
- nushell: `overlay use scripts/toolchain/fbtenv.nu`

VS Code finds the toolchain through the `.toolchain` link, without the environment from `fbtenv`.

On Linux, the toolchain needs `libudev1`. To use the Debug Probe without root, also install the udev rules from the [toolchain README](https://github.com/flipperdevices/flipperone-mcu-toolchain#host-requirements).

## Set up VS Code

:::hint{type="info"}
The [How to build firmware](How-to-build-firmware.md) page describes the Raspberry Pi Pico Project extension flow. The repository now ships the `vscode_template` folder, which contains the CMake presets, tasks, and debug configurations used on this page.
:::

:::::WorkflowBlock
::::WorkflowBlockItem
Open the `flipperone-mcu-firmware` folder in Visual Studio Code.
::::
::::WorkflowBlockItem
Copy the contents of `vscode_template` into a `.vscode` folder in the repository root. On macOS and Linux, run:

```bash
cp -r vscode_template .vscode
```

On Windows, copy the files in File Explorer. Copy the template again when it changes after a `git pull`.
::::
::::WorkflowBlockItem
Install the recommended extensions. VS Code shows a prompt when you open the folder with the `.vscode` folder in place. The list is in `vscode_template/extensions.json`:

- Cortex-Debug (`marus25.cortex-debug`)
- CMake Tools (`ms-vscode.cmake-tools`)
- clangd (`llvm-vs-code-extensions.vscode-clangd`)
- Serial Monitor (`ms-vscode.vscode-serial-monitor`)
::::
::::WorkflowBlockItem
Open the CMake Tools panel in the sidebar and select the configure preset for your hardware revision:

- `f2, debug` (preset `f2-debug`) for rev. `2.F0B1C2`
- `f1, debug` (preset `f1-debug`) for rev. `F0B0C1`
::::
:::::

The debug configurations build the preset selected in CMake Tools, so select the preset before you start a debug session.

## Start a debug session

The template contains four debug configurations:

| Configuration | What it does |
| --- | --- |
| **Debug (FreeRTOS)** | Builds the selected preset, flashes the firmware to slot A over SWD, stops at `main`, and lists FreeRTOS tasks as threads |
| **Debug Attach (FreeRTOS)** | Attaches to the running firmware without a build, and lists FreeRTOS tasks as threads |
| **Debug** | Same as Debug, without the FreeRTOS task list |
| **Debug Attach** | Same as Debug Attach, without the FreeRTOS task list |

To start the debugger:

:::::WorkflowBlock
::::WorkflowBlockItem
Connect the Debug Probe to the debug port of Flipper One and to your computer over USB.
::::
::::WorkflowBlockItem
Open the **Run and Debug** view in the sidebar (`Ctrl+Shift+D` on Windows and Linux, `Cmd+Shift+D` on macOS).
::::
::::WorkflowBlockItem
Select **Debug (FreeRTOS)** in the list at the top.
::::
::::WorkflowBlockItem
Click **Start Debugging** (`F5`). VS Code builds the firmware, flashes it to slot A, starts it, and stops at `main`.
::::
:::::

Use **Continue** (`F5`), **Step Over** (`F10`), **Step Into** (`F11`), **Step Out** (`Shift+F11`), and **Pause** (`F6`). To set a breakpoint, click to the left of a line number in the source code.

:::hint{type="warning"}
Cores left halted by a debugger make Flipper One look frozen. When a debug session ends, the debugger detaches and lets both cores run. If the device stays frozen, run `monitor f1_resume` in the gdb console (the Debug Console in VS Code), or start a new debug session and continue.
:::

## Inspect FreeRTOS tasks

With **Debug (FreeRTOS)** or **Debug Attach (FreeRTOS)** active, the debugger reads the FreeRTOS task list and shows each task as a thread:

- Open the **Threads** view in the Run and Debug panel. Each FreeRTOS task is shown as a thread.
- Select a task to see its call stack in the **Call Stack** view and its variables in the **Variables** view.
- Set a breakpoint in a task and continue. When the breakpoint stops the firmware, select the task in the Threads view to see where it stopped.
- The **Flipper One Logs** output channel shows the log from the MCU over RTT.

FreeRTOS thread awareness comes from Cortex-Debug. The template enables it with `"rtos": "FreeRTOS"` in the two FreeRTOS configurations. If you edit the launch configurations, keep this line in the FreeRTOS variants.

## Source paths

A built firmware image stores source paths as `/src`, generated files as `/build`, and the Pico SDK as `/sdk`. gdb reports `No such file or directory` for source files until it gets the local paths. The template runs these commands before it connects:

```
set substitute-path /src ${workspaceFolder}
set substitute-path /build ${workspaceFolder}/build/current
set substitute-path /sdk ${workspaceFolder}/.toolchain/pico-sdk
```

Keep these lines when you edit the launch configurations. When you start gdb by hand, add them to the start command.

## Crashes

The firmware doesn’t reboot after a crash. It prints a crash report to the log and halts, and nothing from the report survives a reset. Keep a debug session attached so the log stays visible in the **Flipper One Logs** channel, or run OpenOCD and gdb, while you test code that can crash. The [Debugging guide](https://github.com/flipperdevices/flipperone-mcu-firmware/blob/dev/docs/Debugging.md#crashes) in the repository explains the report format and how to map it to source lines.

## Debug without VS Code

With the toolchain set up and the Debug Probe attached, start OpenOCD:

```bash
openocd -f interface/cmsis-dap.cfg -f debug/flipperone-mcu.cfg
```

To see FreeRTOS tasks as threads, add the RTOS configuration for the core:

```bash
openocd -f interface/cmsis-dap.cfg -f debug/flipperone-mcu.cfg -c "rp2350.cm0 configure -rtos FreeRTOS"
```

Then connect gdb from a second terminal:

```bash
arm-none-eabi-gdb build/current/flipperone-mcu-firmware.elf -ex "target extended-remote :3333"
```

When more than one Debug Probe is connected, add `-c "adapter serial <serial>"` before the board configuration in the OpenOCD command. More details are in the [Debugging guide](https://github.com/flipperdevices/flipperone-mcu-firmware/blob/dev/docs/Debugging.md).
