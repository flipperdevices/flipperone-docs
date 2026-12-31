---
title: Community
slug: community
---

Flipper One has an active community of developers building tools, libraries, integrations, and guides around it. This page lists community-driven projects related to Flipper One development.

:::hint{type="warning"}
**Community projects are independent of Flipper Devices.**

The projects listed here are created and maintained by community members, not by Flipper Devices. Flipper Devices does not own, endorse, audit, or maintain them, and makes no guarantees about their quality, safety, or continued availability. Use them at your own discretion.
:::

***

## Contributing a project

If you've built something around Flipper One and would like it listed here, open a pull request to the [flipperone-docs](https://github.com/flipperdevices/flipperone-docs) repository and add your project to this page.

To keep the list useful, include:

- **Project name** — a short, descriptive name.
- **Link** — a URL to the repository, release page, or documentation.
- **Description** — one or two sentences on what it does and who it's for.
- **Author** — your GitHub username or handle.

Follow the [contribution guide](../resources/docs/About-Docs.md#how-to-contribute) for pull request instructions.

***

## Projects

### Flipper One UI Lab

A container-based lab for running and inspecting the public Flipper One Linux userspace and `fake-flipctl2` UI harness from a desktop browser — no physical hardware required. Provides a device-shell overlay, an API hooks panel for mocking device responses, and two images: a fast dev image and a rootfs-based image closer to real device userspace.

- Author: kalicyh
- GitHub: https://github.com/kalicyh/flipperone-lab

### FlopaLab

A browser-based test environment for Flipper One app developers. It runs FlipCTL apps without physical hardware and lets developers share reproducible test scenarios and export bug reports with logs and screenshots.

- Author: [@aifadetri](https://github.com/aifadetri)
- GitHub: https://github.com/aifadetri/FlopaLab
- Demo: https://aifadetri.github.io/FlopaLab/launch.html

### qFlipper Hub

qFlipper Hub is an independent companion app designed to mirror and control a connected Flipper Zero, browse its files, and check its status using Flipper One’s built-in screen and buttons. A development preview is available; testing on physical Flipper One hardware is still pending.

- Author: ANTONiO-eagle
- GitHub: https://github.com/ANTONiO-eagle/qflipper-hub

### mt7921-iq-tx

Experimental open-source tools for transmitting custom I/Q signals with the MediaTek MT7921AU, a close relative of the Wi-Fi chip in Flipper One. It’s for SDR developers who test over a cable, not on the air. So far it has only transmitted from one USB adapter, and testing on a physical Flipper One is still pending.

- Author: [@Marq-Dev](https://github.com/Marq-Dev)
- GitHub: https://github.com/Marq-Dev/mt7921-iq-tx
- Flipper One notes: https://github.com/Marq-Dev/mt7921-iq-tx/blob/main/docs/flipper-one.md
