# T1 CustomX FW

[![Release](https://img.shields.io/badge/release-preview--3-b62933)](https://github.com/AlphaStudioDE/T1-CustomX-FW/releases/tag/preview-3) ![Hardware](https://img.shields.io/badge/hardware-T1_Pro_H35-d87523) ![Stock firmware](https://img.shields.io/badge/stock_OEM-1.0.6-586574) ![Status](https://img.shields.io/badge/status-hardware_preview-407bac)

**CustomX is optional firmware for the Hanboost T1 Pro H35.** It runs alongside the factory firmware, so you can choose either one when you turn on the engraver. The current hardware preview targets the 8 MiB H35 with stock OEM 1.0.6.

[First installation](#first-installation) · [ESP32 touchscreen firmware and guide](esp32-screen/) · [Develop an app for CustomX](developers/) · [Screenshots](#screenshots) · [Release notes and checksums](https://github.com/AlphaStudioDE/T1-CustomX-FW/releases/tag/preview-3)

## What CustomX adds

- **Firmware choice at startup.** The independent launcher lets you switch between CustomX and Hanboost. Leave it alone and it starts your last choice after the countdown.
- **Two extra laser power profiles.** SmoothStep adjusts power at each motor step during acceleration. BeamSmooth gradually reduces power during braking, by up to 15% of the calculated M4 power. Standard M4 remains available.
- **A toolpath preview before engraving.** See where the design sits on the 55 × 55 mm bed. Keep the file coordinates or place the design using its center or a corner.
- **Resumable transfers to the T1 card.** Send G-code from your browser in small chunks. After an interrupted transfer, the client can continue from the last saved offset. You choose when to start the job.
- **Folder browsing on the optional touchscreen.** With OEM 1.0.6 the panel offers files from the card’s root. With CustomX you can open subfolders, select a job there, or copy a file from the screen’s own card to the T1.
- **Wi-Fi profiles with priorities.** Keep the device hotspot available while connected to home Wi-Fi. Reorder saved networks, connect to one manually, or update its password in the web panel.

## Screenshots

<p align="center"><a href="docs/images/launcher.png"><img src="docs/images/launcher.png" width="800" alt="CustomX Launcher showing the two firmware choices alongside the Wi-Fi manager"></a></p>

The launcher gives you a choice at power-on. Select **CustomX** or **Hanboost** on the left. On the right, choose a home network or change the order of your saved networks.

| Control the engraver | Prepare the hardware |
| --- | --- |
| [![CustomX web panel with files, job preview and Wi-Fi controls](docs/images/controller.png)](docs/images/controller.png) | [![USB wizard with an overview of the H35 board and a close-up of its BOOT pads](docs/images/installer.png)](docs/images/installer.png) |
| The controller panel opens files from the T1 card and previews their placement on the bed. | The first page of the USB wizard shows the two jumper pads. Click either photo in the wizard to enlarge it. |

The browser screenshots use the built-in offline preview with sample data. Click any screenshot for the full-size view.

## First installation

> [!IMPORTANT]
> This hardware preview is for a **stock Hanboost T1 Pro H35 with 8 MiB flash and the supported OEM 1.0.6 image**. The first-install migration was tested offline. End-to-end verification on a physical stock unit with this exact public package is still pending.

### 1. Download the wizard for your computer

| Computer | Download | Open it |
| --- | --- | --- |
| Windows x64 | [Windows installer](https://github.com/AlphaStudioDE/T1-CustomX-FW/releases/download/preview-3/CustomX-H35-First-Install.exe) | Open the EXE. |
| Linux x86_64 | [AppImage](https://github.com/AlphaStudioDE/T1-CustomX-FW/releases/download/preview-3/CustomX-H35-First-Install-linux-x86_64.AppImage) or [DEB](https://github.com/AlphaStudioDE/T1-CustomX-FW/releases/download/preview-3/CustomX-H35-First-Install-linux-amd64.deb) | Make the AppImage executable and open it, or install the DEB and launch **CustomX H35 Installer** from the applications menu. |
| Mac with Apple silicon | [ARM64 disk image](https://github.com/AlphaStudioDE/T1-CustomX-FW/releases/download/preview-3/CustomX-H35-First-Install-macOS-arm64.dmg) | Open the DMG, drag the app into Applications and open it there. |
| Mac with Intel | [Intel disk image](https://github.com/AlphaStudioDE/T1-CustomX-FW/releases/download/preview-3/CustomX-H35-First-Install-macOS-x86_64.dmg) | Follow the same DMG steps. **About This Mac** shows which chip you have. |

Linux builds target glibc 2.35 or later and were tested on Ubuntu 22.04. Your account needs access to the USB serial port. The macOS previews are ad-hoc signed and have not been notarized by Apple.

The screenshots below show the English Windows wizard with an example USB port and backup folder. The write and verification screens are illustrated offline. Click any image to see the labels at full size.

### 2. Put the T1 Pro into installation mode

1. Close any application using the T1 serial port. Disconnect **all cables** from the engraver, including power and USB.
2. Open the first wizard page. Match your board to its photos and fit a stable jumper across **only the marked GPIO0 and GND pads** while the board is disconnected. If the board differs from the photo, stop here.
3. Connect the power cable first, then connect a USB **data** cable to the computer. Leave the jumper in place through installation and verification.
4. Tick the confirmation box and choose **Next**.

[![Prepare device with the confirmation box checked and Next enabled](docs/images/step-prepare.png)](docs/images/step-prepare.png)

### 3. Choose where to keep your backup

On the second wizard page, keep **both** the full 8 MiB backup and the full post-install verification selected. Choose a folder you can find again, then select **Next**. The backup belongs to this particular T1. Keep it if you ever need to resume an interrupted installation.

[![Backup and verification with both options checked, Choose backup folder and Next](docs/images/step-backup.png)](docs/images/step-backup.png)

### 4. Select the T1 and prepare the installation

Choose the engraver’s USB serial port, often listed as **USB-SERIAL CH340**, then select **Next**. If it is missing, check the data cable and serial-port permissions and refresh the list.

Select the port assigned to your engraver. The example uses **COM8**.

[![USB-SERIAL CH340 selected on example port COM8](docs/images/step-port.png)](docs/images/step-port.png)

The operation page initially selects **Check connection**. To install, select **Install launcher, OEM and CustomX**, then **Prepare installation**. Despite the operation label, the wizard preserves your existing OEM application in place. It checks the stock layout and free space, saves the selected backup, and lists the components it plans to write.

[![Choose action with Install launcher, OEM and CustomX selected and Prepare installation enabled](docs/images/step-install.png)](docs/images/step-install.png)

### 5. Confirm the write and wait for verification

Check the port and component list, then select **Install now**. Keep the jumper, power and USB connected until the wizard reports successful verification. The wizard reads back each written part and, with the default settings, compares the full 8 MiB.

[![Review the port and four components before pressing Install now](docs/images/step-review.png)](docs/images/step-review.png)

When **Writing and verifying…** appears, wait for the completion message before disconnecting anything.

[![Write and verification in progress with Close disabled](docs/images/step-writing.png)](docs/images/step-writing.png)

### 6. Boot the launcher and choose firmware

[![Installation verified message, launcher Wi-Fi instructions, panel address and Close button](docs/images/step-finished.png)](docs/images/step-finished.png)

After verification, disconnect **both power and USB**. Remove the jumper while the board is unpowered, then reconnect power. On your computer or phone, join the open network named **CustomX-Launcher-XXXXXX** (the suffix varies by unit) and open **http://192.168.4.1** during the startup countdown.

Opening the launcher pauses the countdown. Select **CustomX** to try the new firmware or **Hanboost** to boot your factory firmware. On later power-ups the launcher starts your last choice after the configured delay.

### If installation was interrupted

If the write is interrupted, repeat the preparation steps for the same T1. On the operation page choose **Resume interrupted installation** and select that unit’s original pre-install backup. Use **Choose pre-installation backup…** to select the file, then choose **Prepare installation** and review the proposed writes.

[![Resume interrupted installation selected and Choose pre-installation backup button visible](docs/images/step-resume.png)](docs/images/step-resume.png)
