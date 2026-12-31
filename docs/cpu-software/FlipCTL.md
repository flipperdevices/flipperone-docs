---
title: FlipCTL
slug: cpu-software/flipctl
docTags:
createdAt: Sun Apr 26 2026 18:22:16 GMT+0000 (Coordinated Universal Time)
updatedAt: Tue Apr 28 2026 13:18:11 GMT+0000 (Coordinated Universal Time)
---

## Flipper's Universal Control Interface

::Image[]{src="/files/pics/flipctl_scheme.png" alt="FlipCTL logic scheme"}

FlipCTL is a **lightweight GUI framework for embedded and headless Linux systems**, designed as a modern replacement for traditional HMI (Human-Machine Interface) solutions. Originally built for Flipper One, it runs on any Linux system, from servers and routers to single-board computers, with no desktop environment required.

The core idea: instead of running a desktop GUI (GNOME, KDE) on a tiny screen, FlipCTL provides a **pixel-rendered, navigation-friendly interface** — similar in spirit to `nmtui` or Midnight Commander, but graphically richer and hardware-aware.

***

## The problem FlipCTL solves

:::Iframe{code="<video&#xA;    autoplay muted loop playsinline style=&#x22;width: 100%; margin: 0 !important;&#x22;&#xA;    src=&#x22;https://cdn.flipper.net/desktopUI_VS_FlipCTL.mp4&#x22;&#xA;></video>&#xA;<div class=&#x22;text-center mt-2.5 text-gray-400 pb-5&#x22;>&#xA;Desktop vs small-screen optimized interface&#xA;</div>" iframeHeight="500"}

:::

Existing GUI solutions for embedded computers, also known as HMI (Human-Machine Interface), have several pain points:

- **Need a graphical desktop (Xorg or Wayland) to run** — don't work on headless servers, routers, or embedded devices.

- **Desktop UIs are hard to use** with a d-pad or joystick.

- **CLI tools have no unified wrapper** — you need a keyboard and a terminal to run interactive commands like `ping` or `nmap`.

- **Existing control panels are complex** to install and configure.

***

## Current implementation

FlipCTL is the interface that ships with Flipper OS. On Flipper One, it runs as `/usr/bin/flipctl` under `flipctl.service`, renders the built-in 256 × 144 px panel, and reads the physical controls. To build it from source on another Linux system, see the [flipctl-slint repository](https://github.com/flipperdevices/flipctl-slint).

FlipCTL provides the user interface, system status, and the App Manager for installing apps. FlipCTL apps and the app catalogue live in [flipctl-apps](https://github.com/flipperdevices/flipctl-apps).

### Frontends

The current FlipCTL implementation has three frontends:

- **Flipper One:** built-in 256 × 144 px LCD via DRM/KMS and the physical buttons via evdev. This is the primary target; FlipCTL runs as `/usr/bin/flipctl` under `flipctl.service`.
- **Browser view (Web UI):** served by FlipCTL at `http://<device>:8899/`. It shows the live screen and a control pad laid out like the hardware, and is used for remote control and UI testing.
- **TUI (Text UI):** the same view models rendered in a character grid for a serial console. It is built with the optional `tui` Cargo feature (Cursive over crossterm).

The standalone desktop app and the FlipCTL Control Panel are not part of the current implementation. The Control Panel is a separate hardware project whose design is not finalized.

***

## Physical interface

![Flipper One controls](/files/pics/controls-explainer.png)

### Screen

- **Diagonal:** 2.39 inch
- **Resolution:** 256 × 144 px
- **Depth:** 6-bit grayscale (64 shades)

### Soft keys

Flipper One has five app-defined buttons.

<table isTableHeaderOn="true" columnWidths="100,560">
  <tr align="center">
    <td>
      <p>Button</p>
    </td>
    <td>
      <p>Default Role</p>
    </td>
  </tr>
  <tr>
    <td>
      <p><strong>Escape</strong></p>
    </td>
    <td>
      <p>Exit app / cancel / go back</p>
    </td>
  </tr>
  <tr>
    <td>
      <p><strong>View</strong></p>
    </td>
    <td>
      <p>Help, tooltips, toggle view mode</p>
    </td>
  </tr>
  <tr>
    <td>
      <p><strong>Power</strong></p>
    </td>
    <td>
      <p>Opens Power menu overlay (sleep, backlight, reboot); hold = hardware shutdown regardless of system state</p>
    </td>
  </tr>
  <tr>
    <td>
      <p><strong>Edit</strong></p>
    </td>
    <td>
      <p>Edit fields, switch view types</p>
    </td>
  </tr>
  <tr>
    <td>
      <p><strong>Run</strong></p>
    </td>
    <td>
      <p>Confirm / OK / next step / start</p>
    </td>
  </tr>
</table>

The Power button is intercepted at the MCU level — it works even if the OS is frozen, similar to a hardware power button on a standard PC.

### D-Pad + back button

The D-Pad is used for standard directional navigation: up / down / left / right / center (OK).
Back button returns to the previous screen; functionally mirrors Escape in most contexts.

### App switcher button

The app switcher button shows all running applications and allows switching between them — similar to a double-tap home button on older phones.

### Touchpad (optional)

Only exist on Flipper One, completely optional and can be used to speed up scrolling and navigation. It duplicates the functions of the D-pad:

* Scrolling through lists
* Navigating the on-screen keyboard
* Quick directional input (left / right / up / down).

### PTT button (optional)

A PTT (Push-to-Talk) button is a programmable button originally designed for walkie-talkie use (press and hold to transmit audio). On Flipper One it may serve secondary UI functions like screen lock.

***

## FlipCTL Control Panel

![](/files/pics/flipctl-control-panel-raspberry-pi.jpg)

![](/files/pics/flipctl-control-panel-in-rack.jpg)

FlipCTL Control Panel - a compact device featuring the same display as the Flipper One and the same set of controls, except for the touchpad and the PTT (Push-to-Talk) button.

FlipCTL Control Panel can be:
* Placed on a desk
* Mounted directly to a single-board computer, such as a Raspberry Pi
* Mounted on a server or server rack

FlipCTL Control Panel connects to a Linux-based system to provide a physical human–machine interface (HMI) for headless servers, routers, and embedded devices, without requiring a desktop environment. The hardware design and connection options for this project haven't been finalized yet — you can join the open discussion: [FlipCTL Control Panel hardware design](https://github.com/flipperdevices/flipperone-hardware/issues/133)

***

## FlipCTL architecture

FlipCTL is a Rust application with a [Slint](https://slint.dev/) user interface. Its source is in [flipctl-slint](https://github.com/flipperdevices/flipctl-slint).

- **Shared UI library (`flipper-ui`):** the Slint components, design tokens (`tokens.toml`), view models, and input/output handling for the panel, browser view, and TUI.
- **FlipCTL app:** the `flipctl` binary. It runs as a systemd service on Flipper One and provides the UI, system status, and App Manager.
- **App framework (`flipctl-app`):** the components and APIs that apps use to draw themselves, handle keys, and access shared status data.
- **Apps:** live in [flipctl-apps](https://github.com/flipperdevices/flipctl-apps) and are installed from the App Manager as AppImages in `~/Apps`. Each app pins the framework revision it builds against. Apps can be Rust crates, bundles with their own `AppRun`, or scripts with a manifest embedded in the script header. See [Writing an app](https://github.com/flipperdevices/flipctl-apps/blob/dev/docs/apps.md).

The data and UI logic are separated from the output frontend, so the panel, browser view, and TUI show the same UI.

Source code is MIT-licensed. The distributed `flipctl` binary and any app binary that links the framework are GPL-3.0-only because they link Slint. Fonts have their own licenses; see [flipctl-fonts](https://github.com/flipperdevices/flipctl-fonts).

***

## How to contribute

### Report an issue

To report a bug or request a change in the Flipper One interface:

1. Search the existing issues in [flipctl-slint](https://github.com/flipperdevices/flipctl-slint/issues), [flipctl-apps](https://github.com/flipperdevices/flipctl-apps/issues), and [flipperone-ui](https://github.com/flipperdevices/flipperone-ui/issues) to see whether it has already been reported.
2. Open a new issue in the repository that matches the problem:
   - **FlipCTL core, UI framework, panel, browser view, or TUI:** [open a new issue in flipctl-slint](https://github.com/flipperdevices/flipctl-slint/issues/new)
   - **An app installed from App Manager:** [open a new issue in flipctl-apps](https://github.com/flipperdevices/flipctl-apps/issues/new)
   - **A UI design idea or concept:** [open a new issue in flipperone-ui](https://github.com/flipperdevices/flipperone-ui/issues/new) or comment on a task in the [UI task tracker](https://github.com/orgs/flipperdevices/projects/12)
3. Describe what you did, what you expected, and what happened instead. Include the Flipper One hardware revision, Flipper OS build, and a screenshot or log if they help explain the problem.

You can read more about the UI design process and contribution workflow on the [About User Interface](../user-interface/About-User-Interface.md) page.

### Contribute code

- **FlipCTL core, UI framework, and frontends:** open a pull request in [flipctl-slint](https://github.com/flipperdevices/flipctl-slint). The repository README covers the build, deploy, and test commands.
- **Apps:** open a pull request in [flipctl-apps](https://github.com/flipperdevices/flipctl-apps). See [Writing an app](https://github.com/flipperdevices/flipctl-apps/blob/dev/docs/apps.md) for the app structure, build, and publishing steps.
- **Design:** see [How to contribute](../user-interface/About-User-Interface.md#how-to-contribute) on the About User Interface page.
