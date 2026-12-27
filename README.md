# T1 CustomX FW

[![Release](https://img.shields.io/badge/release-preview--6-b62933)](https://github.com/AlphaStudioDE/T1-CustomX-FW/releases/tag/preview-6) ![Hardware](https://img.shields.io/badge/hardware-T1_Pro_H35-d87523) ![Stock firmware](https://img.shields.io/badge/stock_OEM-1.0.6-586574) ![Status](https://img.shields.io/badge/status-hardware_preview-607bac)

**CustomX is optional firmware for the Hanboost T1 Pro H35.** It runs alongside the factory firmware, so you can choose either one when you turn on the engraver. The current hardware preview targets the 8 MiB H35 with stock OEM 1.0.6.

[Install or repair](#install-or-repair-customx) · [Using the launcher and CustomX](#using-the-launcher-and-customx) · [ESP32 touchscreen firmware and guide](esp32-screen/) · [Develop an app for CustomX](developers/) · [Screenshots](#screenshots) · [Release notes and checksums](https://github.com/AlphaStudioDE/T1-CustomX-FW/releases/tag/preview-6)

## What CustomX adds

- **Firmware choice at startup.** The independent launcher lets you switch between CustomX and Hanboost. Leave it alone and it starts your last choice after the countdown.
- **A choice of power profiles.** Standard M4 is the default. SmoothStep adjusts power at each motor step. BeamSmooth tapers power during braking. BeamSmooth Adaptive also accounts for the turn and the length of the next segment. Both BeamSmooth profiles reduce calculated M4 power by at most 15%.
- **A toolpath preview before engraving.** See where the design sits on the 55 × 55 mm bed. Keep the file coordinates or place the design using its center or a corner.
- **Resumable transfers to the T1 card.** Send G-code from your browser in small chunks. After an interrupted transfer, the client can continue from the last saved offset. You choose when to start the job.
- **Folder browsing on the optional touchscreen.** With OEM 1.0.6 the panel offers files from the card’s root. With CustomX you can open subfolders, select a job there, or copy a file from the screen’s own card to the T1.
- **Wi-Fi profiles with priorities.** Keep the device hotspot available while connected to home Wi-Fi. Reorder saved networks, connect to one manually, or update its password in the web panel.

### New in Preview 6

Use [Laser Studio 0.108.0](https://github.com/AlphaStudioDE/LaserStudio/releases/tag/v0.108.0) or its FreedomSlicer module with **CustomX over USB** for the new native job controls.

- **BeamMap and BeamSmooth Adaptive.** Compare four power profiles on the same drawing before you start. The map estimates PWM exposure. Material colour and optical output can differ.
- **Live Engraving and Machine Health.** Follow the commanded path and see feed, power and job progress. Check homing results, operating times and alarm counts since startup.
- **Raster Engine V1.** Send up to 18 points from a raster row in one request. The controller can carry speed through power changes along a straight line.
- **Job Recovery.** Review the last checkpoint and choose where to resume an interrupted native job. Check alignment before confirming homing and starting the recovery job. Recovery never starts automatically.

SmartScan, SmartHeat and Precision Engine prepare the toolpath in Laser Studio. The [LS1 integration guide](developers/studio-extensions.md) explains how desktop apps can detect the new controller features.

## Support CustomX

I develop CustomX in my spare time. If it helps you get more out of your T1, a contribution helps me buy materials for test engravings and keep working on new features. Thanks to everyone who tests a release, reports a bug or buys me a coffee!

[![Support CustomX on PayPal](https://img.shields.io/badge/PayPal-003087?style=for-the-badge&logo=paypal&logoColor=white)](https://paypal.me/damianbor) [![Buy Me a Coffee](https://img.shields.io/badge/Buy_Me_a_Coffee-FFDD00?style=for-the-badge&logo=buymeacoffee&logoColor=black)](https://buymeacoffee.com/damianborkh)

## Screenshots

<p align="center"><a href="docs/images/launcher.png"><img src="docs/images/launcher.png" width="800" alt="CustomX Launcher showing the two firmware choices alongside the Wi-Fi manager"></a></p>

The launcher gives you a choice at power-on. Select **CustomX** or **Hanboost** on the left. On the right, choose a home network or change the order of your saved networks.

| Control the engraver | Install or repair over USB |
| --- | --- |
| [![CustomX web panel with files, job preview and Wi-Fi controls](docs/images/controller.png)](docs/images/controller.png) | [![Welcome screen with automatic USB reset selected](docs/images/step-prepare.png)](docs/images/step-prepare.png) |
| The controller panel opens files from the T1 card and previews their placement on the bed. | Start with power and a USB data cable. The wizard also includes an illustrated fallback if automatic BOOT fails. |

The browser screenshots use the built-in offline preview with sample data. Click any screenshot for the full-size view.

## Install or repair CustomX

> [!IMPORTANT]
> Preview 6 supports the **Hanboost T1 Pro H35 with 8 MiB flash and the supported OEM 1.0.6 image**. Tests for this release used virtual flash and QEMU. End-to-end testing on a physical T1 is pending.

Use the USB wizard for a first installation or to repair an existing CustomX installation. It rewrites **CustomX, the launcher, the partition table and the bootloader**, even when a component already matches. It keeps the original Hanboost firmware and user data on your T1. For a single firmware update, use the launcher's web panel.

**Already using the launcher?** Download [the Preview 6 application BIN](https://github.com/AlphaStudioDE/T1-CustomX-FW/releases/download/preview-6/CustomX-T1-Pro-H35-preview-6.bin) and check it against [SHA256SUMS.txt](https://github.com/AlphaStudioDE/T1-CustomX-FW/releases/download/preview-6/SHA256SUMS.txt). Open **Update firmware**, set **Destination** to **CustomX**, select the BIN and click **Review image**. Check the destination before confirming. This BIN belongs only in the CustomX slot. For a first installation choose a USB installer below.

**Optional touchscreen.** The [ESP32-2432S028 ST7789 image and instructions](esp32-screen/) are for the separate display board. The USB wizard includes all four T1 components. The [component archive](https://github.com/AlphaStudioDE/T1-CustomX-FW/releases/download/preview-6/CustomX-H35-Preview-6-components.zip) is provided for inspection. Keep it and the screen image out of the launcher’s firmware picker.

### 1. Download the wizard for your computer

| Computer | Download | Open it |
| --- | --- | --- |
| Windows x64 | [Windows installer](https://github.com/AlphaStudioDE/T1-CustomX-FW/releases/download/preview-6/CustomX-H35-First-Install.exe) | Open the EXE. |
| Linux x86_64 | [AppImage](https://github.com/AlphaStudioDE/T1-CustomX-FW/releases/download/preview-6/CustomX-H35-First-Install-linux-x86_64.AppImage) or [DEB](https://github.com/AlphaStudioDE/T1-CustomX-FW/releases/download/preview-6/CustomX-H35-First-Install-linux-amd64.deb) | Make the AppImage executable and open it, or install the DEB and launch **CustomX H35 Installer** from the applications menu. |
| Mac with Apple silicon | [ARM64 disk image](https://github.com/AlphaStudioDE/T1-CustomX-FW/releases/download/preview-6/CustomX-H35-First-Install-macOS-arm64.dmg) | Open the DMG, drag the app into Applications and open it there. |
| Mac with Intel | [Intel disk image](https://github.com/AlphaStudioDE/T1-CustomX-FW/releases/download/preview-6/CustomX-H35-First-Install-macOS-x86_64.dmg) | Follow the same DMG steps. **About This Mac** shows which chip you have. |

Linux builds target glibc 2.35 or later. The Ubuntu 22.04 packaging job runs the installer self-check on both formats. Your account needs access to the USB serial port. The macOS previews are ad-hoc signed and have not been notarized by Apple.

The examples below use the Windows wizard in English and a simulated T1. Your USB port and backup path will differ. Click any screenshot to enlarge it.

### 2. Connect your T1

1. Connect the T1 power supply, then connect it directly to the computer with a **USB data cable**. A USB-A to USB-C cable shorter than 1.5 m without adapters is recommended.
2. Close other apps using the serial port. Leave the jumper off. Check the box confirming the H35 model and allowing USB reset, then click **Next**.

[![Automatic USB reset confirmed on the welcome screen](docs/images/step-prepare.png)](docs/images/step-prepare.png)

Earlier automatic BOOT tests succeeded on Windows and Linux with a T1 Pro H35. Physical testing on macOS is still pending.

<details>
<summary>Automatic BOOT failed? Show the manual fallback</summary>

Return to the welcome screen and select **Manual BOOT with jumper**. Disconnect power and USB before fitting the jumper. Click either photo to enlarge it and compare your board with the example. If the board differs, stop.

Follow the illustrated instructions, reconnect power and then USB, check the confirmation box and click **Next**. Leave the jumper in place through verification. Remove it only after disconnecting both cables.

[![Manual preparation with board photos and the option to return to automatic BOOT](docs/images/step-manual.png)](docs/images/step-manual.png)

</details>

### 3. Choose backup and verification options

Keep **Save a full backup before installation** checked. Use **Choose backup folder** to pick a private location for the 8 MiB file. Keep this file for recovery on this specific T1. If you skip the backup, this run will not create a recovery file.

The installer verifies every component it writes. For an additional comparison of the entire 8 MiB flash, check **Compare the entire flash after writing**. This option is off by default. Click **Next**.

[![Backup enabled and optional full comparison unchecked](docs/images/step-backup.png)](docs/images/step-backup.png)

### 4. Select the USB port and operation

Select the USB serial port belonging to your T1 and click **Next**. COM8 is just an example. If the port is missing, check the cable and click **Refresh list**.

[![USB-SERIAL CH340 selected in the port list](docs/images/step-port.png)](docs/images/step-port.png)

**Check connection** is optional. It checks whether the ESP32 responds in BOOT mode without reading the firmware or writing to flash. A successful connection alone does not establish compatibility.

Select **Install or repair CustomX** and click **Prepare installation**.

[![Install or repair CustomX selected before preparation](docs/images/step-install.png)](docs/images/step-install.png)

### 5. Review and confirm

Preparation checks compatibility and creates the backup if selected. A count of **1,731,760 bytes** during compatibility checking refers to the OEM image being read. The progress bar resets for each operation. No flash writes occur before confirmation.

Check the port, backup location and four components in the log. Select **Install now** to proceed or **Cancel write** to stop here.

[![Review the four components before clicking Install now](docs/images/step-review.png)](docs/images/step-review.png)

Keep power and USB connected until verification finishes. The current component and its byte count appear above the log.

[![CustomX write in progress with a per-component progress bar](docs/images/step-writing.png)](docs/images/step-writing.png)

### 6. Restart and choose firmware

[![Successful verification with launcher address and desktop shortcut](docs/images/step-finished.png)](docs/images/step-finished.png)

After success, unplug **both cables**. If you used the manual fallback, remove the jumper now. Reconnect power. Join **CustomX-Launcher-XXXXXX** and open [http://192.168.4.1](http://192.168.4.1) or the desktop shortcut during the first 30 seconds. Choose **CustomX** or **Hanboost**. See [Using the launcher and CustomX](#using-the-launcher-and-customx) below.

### If installation was interrupted

Reconnect the same T1 using the preparation steps above. Choose **Resume interrupted installation**, then **Choose pre-installation backup**. Select the verified backup from before the interrupted write, click **Prepare installation** and review the proposed writes. Resume skips components that already match.

[![Resume interrupted installation and choose the matching backup](docs/images/step-resume.png)](docs/images/step-resume.png)

If the installer rejects the partition layout or OEM image, stop. Normal repair requires a recognized layout. Never substitute a backup from another device.

## Using the launcher and CustomX

### Open the launcher during the first 30 seconds

1. Turn on the T1 normally, without a jumper. On your phone or computer, join the open Wi-Fi network **CustomX-Launcher-XXXXXX**. If your phone reports that it has no internet, choose to stay connected.
2. **Open [http://192.168.4.1/](http://192.168.4.1/) before the countdown ends.** Opening the launcher page pauses the countdown. Joining Wi-Fi alone leaves it running. The default window is **30 seconds**.
3. Under **Choose firmware**, select **CustomX** for the CustomX controls or **Hanboost** for the factory firmware. The T1 restarts into your selection and the launcher hotspot disappears. On future starts, letting the timer expire boots your last selection.

**Missed the window?** When the engraver is idle, power it off and on, then repeat steps 1 and 2. This also gets you back to the launcher after using Hanboost.

While the launcher is open, you can also:

- Change **Startup delay** to 10, 20 or 30 seconds for future starts.
- Update a firmware slot. Under **Update firmware**, choose **CustomX** or **Hanboost** as the **Destination**, select the compatible application `.bin` for that slot and click **Review image**. Check the slot and filename before confirming replacement. Keep power connected until the launcher reports the result.
- Configure a home network using the [Wi-Fi Manager instructions below](#connect-through-home-wi-fi).

### Open the CustomX control panel

After choosing **CustomX**, open Wi-Fi settings again. Join **CustomX-T1-XXXXXX** with password **`12345678`**, then reopen [http://192.168.4.1/](http://192.168.4.1/). Look for **Device control**. Both hotspots use the same address. The Wi-Fi network you join determines which panel opens.

| To do this | In the CustomX panel |
| --- | --- |
| Copy a file from your computer or phone | Insert a TF card in the T1. Under **T1 card**, choose a `.gcode`, `.gc` or `.nc` file and click **Send file**. Wait for **Saved on T1**. Starting the job is a separate step. |
| Find and preview a design | Click **Refresh** to list the card. Select a folder and click **Open / preview** to enter it, or **↑ Parent** to go back. Select a file and click **Open / preview** to see its toolpath on the **55 × 55 mm** bed. To reposition it, choose an anchor and X/Y under **Placement** before opening the file. **File coordinates** preserves its original position. |
| Position the machine | With the work area clear, choose **Prepare → Home axes** to physically home the T1. **Frame table** traces the bed perimeter with a low-power beam. For a prepared design, **Job → Frame project** traces its bounds. **Stop positioning** ends a positioning operation. |
| Start and monitor a job | Check the preview and placement, then choose **Start** and confirm. Follow progress under **Job**. Use **Pause**, then **Resume** once paused, or **Stop** and confirm to end the job. |
| Adjust a job or prepare a test | Under **Speed and power**, set the relative percentages and click **Apply**. For a material sample, open **Material test**, choose **8 mm line** or **Three patches**, set power and speed, then click **Prepare test**. Review it before choosing **Start**. |
| Remove a file | While idle, select the file under **T1 card**, click **Delete file** and confirm. **Clear job** releases the prepared job and keeps the file on the card. |

### Connect through home Wi-Fi

1. Open **Wi-Fi Manager** in the panel you are using. Click **Scan networks**, choose your 2.4 GHz network, enter its password and click **Save and connect**.
2. Once connected, note the **home-network address shown in that panel**. Connect your phone or computer to the same home network and open that address in the browser. The device hotspot remains available at [http://192.168.4.1/](http://192.168.4.1/) when connected directly.
3. Move a saved network to the top with the arrows to give it the highest connection priority. The icons beside each network let you **connect now**, **forget the network** or **edit its password**.

The launcher's startup countdown also applies when opening it over home Wi-Fi. Once CustomX boots, use the address reported by CustomX for its own control panel.
