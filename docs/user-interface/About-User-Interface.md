---
title: About User Interface
slug: user-interface/about
docTags: 
createdAt: Sun Apr 26 2026 18:22:16 GMT+0000 (Coordinated Universal Time)
updatedAt: Tue Apr 28 2026 13:36:25 GMT+0000 (Coordinated Universal Time)
---

This page explains the structure of the User Interface sub-project, provides links to its design resources, and outlines how to contribute to Flipper One's UI development.

![About User Interface](/files/pics/ui/about-user-interface/about-ui-main-image.jpg)

The User Interface sub-project covers the visual and interaction design of Flipper One: the on-screen UI, graphic elements, icons, illustrations, and the design assets used to build them.

## How the UI is built

The framework that draws Flipper One's graphical user interface depends on the [operation mode](./Operation-modes.md):

- **MCU Mode:** C and [Clay](https://github.com/nicbarker/clay). Repository: [flipperone-mcu-firmware](https://github.com/flipperdevices/flipperone-mcu-firmware).
- **Boot Menu:** and **Linux Mode** ([FlipCTL](../cpu-software/FlipCTL.md)) - Rust and Slint. Repository: [flipctl-slint](https://github.com/flipperdevices/flipctl-slint).

All modes share the same design components, design rules, fonts and UI logic: navigation, button actions, screen layout. Only the firmware is different: each mode's UI is built by separate software, in separate repositories. MCU Mode and Boot Menu use a limited set of components, only the ones each mode needs.

***

The User Interface sub-project consists of:

- 📐 [Design guide](./Design-guide.md) - components, rules and design principles for building the UI
- ✅ [Task tracker](https://github.com/orgs/flipperdevices/projects/12) - GitHub Project with UI related issues from different repositories
- 🎨 [FlipCTL UI library on Figma](https://www.figma.com/design/U4k0qHkl9JdCu17MEtLFdI/Flipper-One-UI-Assets-library?node-id=0-1&t=zfmlKGksE4iBQ57H-1) - core components for building UI
- 🖼️ [Flipper One — UI on Figma](https://www.figma.com/design/PhlEqdtgjFfcizdVV0qNSR/Flipper-One-UI---Main-board?node-id=368-270&t=YcLCv1SFsc4TCTiV-1) - assembled UI layouts and design documentation

We'd love your feedback. Look for tasks tagged **help wanted** in the task tracker, share your designs in the comments, or contribute directly to the docs.

![User Interface sub-project structure](/files/pics/ui/about-user-interface/ui-structure.png)

***

## 📐 Design guide

The [Design guide](./Design-guide.md) is built automatically from the rules and documentation in the [FlipCTL repository](https://github.com/flipperdevices/flipctl-slint). Components in FlipCTL are the golden image: the documentation and the Figma components are made from them.

***

## ✅ Task tracker

By default, the task tracker is linked to the [FlipCTL repository](https://github.com/flipperdevices/flipctl-slint). But user interface touches many areas and is strongly linked to the firmware and the backend, so an issue can be created in another repository: MCU firmware, Linux, FlipCTL or Mechanics. In that case, select **Flipper One — User Interface & Graphics** as the issue's project: this way the issue appears in the [task tracker](https://github.com/orgs/flipperdevices/projects/12), and we can track it and assign someone to it.

![User Interface task tracker](/files/pics/ui/about-user-interface/ui-task-tracker.png "User Interface sub-project task tracker on GitHub")

**Some tasks are open** to the community and marked with a **help wanted** label. You're welcome to join the discussion on these tasks or submit your design proposals. Just make sure to read the [Contribution guide](./#how-to-contribute) first.

***

## 🎨 FlipCTL UI library on Figma

The [FlipCTL UI library](https://www.figma.com/design/U4k0qHkl9JdCu17MEtLFdI/Flipper-One-UI-Assets-library?node-id=0-1&t=zfmlKGksE4iBQ57H-1) hosts the core Figma components used to build Flipper One's UI. You can browse it in your browser without a paid Figma plan — just open the link.

![FlipCTL UI library on Figma](/files/pics/ui/about-user-interface/figma-library-overview.png "FlipCTL UI library on Figma")

The library has two pages:

- **UI Components** - components that all Flipper One screens are built from. They are based on the components in the [FlipCTL repository](https://github.com/flipperdevices/flipctl-slint).
- **Button Icons for UI flow** - icons of the device buttons for drawing UI flows.

:::hint{type="info"}
If you have a paid Figma plan, you can add the FlipCTL UI library to your team libraries for use across projects. See [Figma's guide to libraries](https://help.figma.com/hc/en-us/articles/360041051154-Guide-to-libraries-in-Figma).
:::

***

## 🖼️ Flipper One — UI on Figma

The [Flipper One — UI](https://www.figma.com/design/PhlEqdtgjFfcizdVV0qNSR/Flipper-One-UI---Main-board?node-id=368-270&t=YcLCv1SFsc4TCTiV-1) board hosts interface development, design assets, illustrations, and source graphics files.

![Flipper One — UI on Figma](/files/pics/ui/about-user-interface/figma-main-board-overview.png "Flipper One — UI on Figma")

The board is split into pages:

- **MCU Mode** - screens for MCU Mode.
- **Boot Menu** - Boot Menu UI.
- **Linux Mode** - screens for Linux Mode.
- **Apps** - screens and flows for each app.
- **FlipCTL Control Board** - screens for the FlipCTL Control Board.
- **Utils** - helper boards for development.

***

## How to open a new issue

If you find a bug or have an idea for the UI, first search the existing issues to make sure your bug or proposal isn't already there: [MCU firmware issues](https://github.com/flipperdevices/flipperone-mcu-firmware/issues) for MCU Mode, [FlipCTL issues](https://github.com/flipperdevices/flipctl-slint/issues) for Boot Menu and Linux Mode.

You can open a new issue in two ways: from the task tracker or from a repository.

### From the task tracker

::::WorkflowBlock
:::WorkflowBlockItem
**Open the task tracker.** Go to the [Flipper One — User Interface & Graphics](https://github.com/orgs/flipperdevices/projects/12) GitHub project.
:::

:::WorkflowBlockItem
**Create an issue.** Click **+ Add item** at the bottom of a column, then select **Create new issue**.

![Add item in the Flipper One — User Interface & Graphics project](/files/pics/ui/about-user-interface/ui-add-item-to-project.png)
:::

:::WorkflowBlockItem
**Check the repository.** By default, the issue is created in the [FlipCTL repository](https://github.com/flipperdevices/flipctl-slint). To create it in another repository, for example [MCU firmware](https://github.com/flipperdevices/flipperone-mcu-firmware) for MCU Mode, click the **←** arrow next to the dialog title, then select the repository in the **Repository** list.

![Change the repository of a new issue](/files/pics/ui/about-user-interface/ui-change-issue-repository.png)

![Select the repository of a new issue](/files/pics/ui/about-user-interface/ui-select-issue-repository.png)
:::

:::WorkflowBlockItem
**Describe the bug or the proposal.** Start the title with **UI:** to mark it as a user interface issue. Attach a screenshot and, for a design proposal, a link to your Figma source file.

![Example of a new UI issue](/files/pics/ui/about-user-interface/ui-new-issue-example.png)
:::

:::WorkflowBlockItem
**Click Create** to submit. The issue is added to the task tracker automatically.
:::
::::

### From a repository

::::WorkflowBlock
:::WorkflowBlockItem
**Open a new issue.** In the [MCU firmware](https://github.com/flipperdevices/flipperone-mcu-firmware/issues) or [FlipCTL](https://github.com/flipperdevices/flipctl-slint/issues) repository, click **New issue**.
:::

:::WorkflowBlockItem
**Describe the bug or the proposal.** Start the title with **UI:** to mark it as a user interface issue. Attach a screenshot and, for a design proposal, a link to your Figma source file.
:::

:::WorkflowBlockItem
**Select the project.** In **Projects**, select **Flipper One — User Interface & Graphics**, so the issue appears in the [task tracker](https://github.com/orgs/flipperdevices/projects/12).

![Select the project for a new UI issue](/files/pics/ui/about-user-interface/ui-new-issue-in-repository.png)
:::

:::WorkflowBlockItem
**Click Create** to submit.
:::
::::

***

## How to contribute

:::hint{type="info"}
To contribute to the User Interface sub-project, you need to have a GitHub account. You can create one on the [GitHub website](https://github.com/signup).
:::

::::hint{type="info"}
**⚠️ Contributions only, no flooding**

To keep collaboration productive, please keep comments on-topic. Open tasks are for contribution-related discussion only. If you have an idea or concern, first turn it into a concrete contribution and share it as a comment on a task. For general questions or discussions, you're always welcome to join the conversation on [social media](https://x.com/Flipper_RND) or [Discord](https://discord.com/invite/flipper)!
::::

![How to contribute to the User Interface sub-project](/files/pics/ui/about-user-interface/ui-how-to-contribute.jpg)

The User Interface sub-project accepts contributions through **comments on open tasks**. Submit your design proposals as comments on a **help wanted** task, including a screenshot and a link to your Figma source file.

All changes and additions to the Design guide must be made as a pull request to the [FlipCTL repository](https://github.com/flipperdevices/flipctl-slint). [Learn more](#)

::::WorkflowBlock
:::WorkflowBlockItem
**Pick a task.** In the [User Interface GitHub project](https://github.com/orgs/flipperdevices/projects/12), browse the open tasks and click the one labeled **help wanted** that you want to contribute to.
:::

:::WorkflowBlockItem
**Create your design.** Use components from the [FlipCTL UI library](https://www.figma.com/design/U4k0qHkl9JdCu17MEtLFdI/Flipper-One-UI-Assets-library?node-id=0-1&t=zfmlKGksE4iBQ57H-1) as a base. You can duplicate the [Flipper One — UI](https://www.figma.com/design/PhlEqdtgjFfcizdVV0qNSR/Flipper-One-UI---Main-board?node-id=368-270&t=YcLCv1SFsc4TCTiV-1) board into your drafts to reuse ready screens: click the dropdown next to the board name and select **Duplicate to your drafts**.

![Duplicate the Flipper One — UI board to your Figma drafts](/files/pics/ui/about-user-interface/figma-duplicate-to-drafts.png)
:::

:::WorkflowBlockItem
**Allow anyone to view your board.** In Figma, open your board's share settings and set general access so reviewers can open your design from the link.

1. Click **Share**.
2. Set access to **Anyone can view**.
3. In Share settings, enable **Viewers can copy, save, and export**.
4. Click **Save**.
5. Click **Copy link**.

:::

:::WorkflowBlockItem
**Write your comment.** Describe your changes, attach a screenshot of your design and paste the link to your Figma source file.

![Good vs bad comment example](/files/pics/ui/about-user-interface/ui-good-vs-bad-comment.png)

Attachment size limit:

- Images: 10 MB
- Videos: 100 MB

:::

:::WorkflowBlockItem
**Click Comment** to submit.
:::
::::

We review all design proposals carefully! We may ask additional questions in the task thread, so please watch for GitHub notifications in your email.
