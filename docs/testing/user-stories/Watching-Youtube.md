---
title: Watching YouTube in a browser
slug: testing/user-stories/watching-youtube
docTags:
---

**Scenario:** A user boots Flipper One into the Desktop profile, connects it to an external monitor, and uses Chromium to watch a video on YouTube.

This story describes using Flipper One as a small desktop computer, for example at a desk or on a trip with a monitor, keyboard, and mouse.

### Preconditions

- Flipper One has enough battery charge for the session, or it is connected to a charger through USB-C1
- An external monitor is connected through HDMI or USB-C1 DisplayPort
- A keyboard and a mouse are connected through USB-A, USB-C2, or Bluetooth
- Internet access is available over Wi-Fi or Ethernet
- The Desktop profile is installed. It is a full Debian desktop environment powered by KDE, with Chromium and MPV with H.264 hardware decoding preinstalled (Dev Log #10)

### Powering on Linux

* The user presses the Power button and selects Start Flipper OS
* The user selects the Desktop profile in the boot menu
* The boot menu works on the device screen, without an external monitor and without a keyboard
* Flipper OS boots into the KDE desktop
* The fully loaded desktop must be ready to use within about 10 seconds after the user selects the profile. The current boot benchmark is 9.5 seconds (Dev Log #9)

### Connecting the monitor

* The user can connect the monitor before or after the Desktop profile boots; the result must be the same in both cases
* The desktop must appear on the monitor and use the monitor's recommended resolution and refresh rate
* HDMI supports up to 4K at 120 Hz. With the default boot target, USB-C1 DisplayPort is limited to 1080p. For 4K over USB-C1 DisplayPort, the user selects the 4K-USB-DisplayPort boot target (see [RK3576 video output](../../hardware/RK3576-Video-output.md))
* The FlipCTL web interface starts in the Desktop profile as well, so the user can reach Flipper One from another device on the same network at `http://<flipper-one-address>:8899`

### Connecting to the network

* The user connects Flipper One to a Wi-Fi network in the KDE network settings, or connects an Ethernet cable
* The user must be able to open a web page in the browser after the connection is up
* The connection must stay up while a video plays

### Using the browser

* The user starts Chromium from the application menu, the taskbar, or the desktop
* Chromium opens a visible window that fits the monitor
* The user opens youtube.com, searches for a video, and starts it
* The video plays with sound, and the sound matches the picture
* The user can pause and resume, seek to another position, change the volume, change the video quality, and switch to fullscreen
* The video plays without frequent interruptions on a normal broadband connection
* If a tab stops responding, the user can close it and continue working in the browser

### Keyboard, mouse, and sound

* The keyboard and the mouse must work after the desktop boots, including input into the Chromium window
* The user must be able to select the audio output in KDE, for example the 3.5 mm audio jack or HDMI
* Changing the volume in KDE must change the volume of the playing video

### Battery life

* Web browsing over Wi-Fi measured 2.5 W, or about 9.6 hours on the 24 Wh battery (Dev Log #11). Video playback uses more power
* The user must be able to see the current power draw in System Monitor in the Desktop profile
* The device must keep working while it charges through USB-C1
* When the battery discharges below 20 percent, a low battery notification must appear on the desktop, with an estimate of the remaining time based on the current power draw
