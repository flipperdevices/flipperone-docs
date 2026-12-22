---
title: Ethernet to Wi-Fi hotspot
slug: testing/user-stories/ethernet-wifi-hotspot
docTags:
---

**Scenario:** A user connects Flipper One to a wired Ethernet network and shares that connection as a Wi-Fi hotspot, using the device as a router.

This story describes a typical setup at home or in a hotel room: internet access is available through an Ethernet cable, and phones, laptops, and other wireless devices need to get online through Flipper One.

### Preconditions

- Flipper One has enough battery charge to run as a router, or it is connected to a charger through USB-C1
- An Ethernet cable with internet access is available
- At least one client device with Wi-Fi is available to check the connection

### Powering on Linux

* The user presses the Power button and selects Start Flipper OS
* The user selects the Router profile in the boot menu
* Flipper OS boots in the Router profile

The Router profile is a minimal Debian system without a desktop environment, configured as a Wi-Fi router. It starts the access point and the network services automatically, so the user doesn't need a terminal to set up the basic router.

### Connecting the uplink

* The user connects the Ethernet cable with internet access to the ETH0 port
* The user can connect the cable before or after the Router profile boots; the result must be the same in both cases
* The WAN interface on ETH0 must get an address and internet access from the provider over DHCP or with the settings saved by the user
* The user must be able to see whether the uplink is connected and has internet access, for example in the FlipCTL web interface

### Wi-Fi hotspot

* The user must be able to find the hotspot name and password without using a terminal, for example in the FlipCTL web interface at `http://<flipper-one-address>:8899`
* The user must be able to change the hotspot name and password, and clients must be able to connect with the new values
* The access point must work in the 2.4 GHz and 5 GHz bands, and in the 6 GHz band where the region allows it
* The access point must support WPA2 and WPA3 security
* The hotspot must keep working while the device is connected as a Wi-Fi client on the same channel

### Client devices

* Several client devices must be able to connect at the same time
* Each client must get an IP address automatically over DHCP, without manual configuration
* Each client must be able to use the internet through Flipper One: web pages load, video plays, and large downloads complete
* A device connected to ETH1 or USB-C must get internet access through the same uplink

### Managing the router

* The FlipCTL web interface must be reachable from the client devices at `http://<flipper-one-address>:8899`, so the user can control Flipper One from a phone or a laptop
* The user must be able to see the connected clients and the uplink status in FlipCTL
* The user must be able to turn the hotspot off and on without rebooting

### Checking the connection

* An `iperf3` server starts automatically on Flipper One, so the user can measure the throughput from a client with `iperf3 -c <flipper-one-address>`
* The connection must stay stable during a test of at least one hour with several clients connected

### Battery life

* Flipper One must work as a router on battery for at least 5 hours on a full charge. The measured power draw for a Wi-Fi router with a wired uplink is 4.5 W, or about 5.3 hours on the 24 Wh battery (Dev Log #11)
* The device must keep routing while it charges through USB-C1
* When the battery discharges below 20 percent, a low battery notification must be shown
