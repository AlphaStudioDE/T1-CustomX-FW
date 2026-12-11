# T1 CustomX FW

**CustomX is experimental firmware for the Hanboost T1 Pro H35.** It runs engraving jobs from the T1’s own TF (microSD) card. A local web panel handles files and settings, and an optional touchscreen lets you work at the machine.

[Download the first-install wizard for Windows, Linux and macOS](https://github.com/AlphaStudioDE/T1-CustomX-FW/releases/tag/preview-3) · [Download preview components](https://github.com/AlphaStudioDE/T1-CustomX-FW/releases/tag/preview-1)

## What can I install today?

| Component | Intended hardware | Availability |
| --- | --- | --- |
| CustomX controller firmware | Hanboost T1 Pro H35, 8 MiB | Included in the first-install wizard for stock H35 units with the recognized OEM 1.0.6 image. |
| CustomX protocol simulator | Windows x64 | Offline command-line build for exploring the controller protocol without a machine. |
| CustomX Launcher | T1 Pro H35 already using the CustomX dual-slot layout | Compiled launcher application for an existing installation. |
| Touchscreen panel | ESP32-2432S028 with classic ESP32, 4 MiB flash and ST7789 display | Standalone display firmware. Works over Wi-Fi with supported features of OEM 1.0.6 or CustomX. |

**For a stock T1 Pro H35**, use the first-install wizard for your computer. Confirm the Pro H35 model on your unit. The wizard checks the ESP32, flash capacity (8 MiB), OEM application, partition layout and available flash space. The standard T1 and unverified OEM versions are outside this preview.


## CustomX controller

Choose a G-code file on the T1 card, check the toolpath preview against the 55 × 55 mm work area, then start the job. The controller reads the file locally. The panel can show progress and request a pause or resume. CustomX also provides standard M4 and experimental SmoothStep and BeamSmooth power profiles.

The web panel accepts engraving files from a computer. Files are sent in 4 KiB blocks. If a Wi-Fi acknowledgement is lost, the client can query the saved offset and continue. The final filename becomes available after the transfer completes. Uploading and starting are separate actions.

## Try CustomX on Windows without a T1

Download **CustomX-Protocol-Simulator-Windows-x64.exe**, then open PowerShell in its folder. Create an empty directory for the simulated job and start the console:

```powershell
mkdir customx-demo
.\CustomX-Protocol-Simulator-Windows-x64.exe customx-demo --simulate
```

Type `LS1 HELLO` to identify the controller and `LS1 STATUS` to see its job state. Press Ctrl+C to exit. This is a command-line protocol simulator with local files and virtual execution. It does not open a serial port.

## Launcher

At power-on, choose CustomX or Hanboost. If you leave the launcher alone, it starts the last selected firmware after the configured delay. Connect to the device’s launcher hotspot and open **http://192.168.4.1**, or use the T1’s assigned IP address on your home Wi-Fi. Opening the panel pauses the countdown. The Wi-Fi manager supports scanning, saved networks, priority changes and password updates. Manage the launcher from a trusted network: devices with access to the panel can operate its controls.

The launcher download is an **application-only service image** for the existing H35 CustomX layout. The web updater’s CustomX and Hanboost destinations are for the controller applications. Do not select either one for a launcher image.

### USB installer

| Computer | Download | How to open |
| --- | --- | --- |
| Windows x64 | [EXE](https://github.com/AlphaStudioDE/T1-CustomX-FW/releases/download/preview-3/CustomX-H35-First-Install.exe) | Open the wizard. |
| Linux x86_64 | [AppImage](https://github.com/AlphaStudioDE/T1-CustomX-FW/releases/download/preview-3/CustomX-H35-First-Install-linux-x86_64.AppImage) or [Debian package](https://github.com/AlphaStudioDE/T1-CustomX-FW/releases/download/preview-3/CustomX-H35-First-Install-linux-amd64.deb) | Make the AppImage executable and open it, or install the DEB and open CustomX H35 Installer from the applications menu. |
| Mac with Apple silicon | [DMG for ARM64](https://github.com/AlphaStudioDE/T1-CustomX-FW/releases/download/preview-3/CustomX-H35-First-Install-macOS-arm64.dmg) | Open the disk image and drag the app into Applications. |
| Mac with Intel | [DMG for Intel](https://github.com/AlphaStudioDE/T1-CustomX-FW/releases/download/preview-3/CustomX-H35-First-Install-macOS-x86_64.dmg) | Open the disk image and drag the app into Applications. |

The Linux packages target x86_64 systems with glibc 2.35 or later. USB access requires permission to open the serial port, typically through the dialout group on Ubuntu. The macOS preview uses an ad-hoc signature and has not been notarized by Apple. Gatekeeper may require approval in Privacy & Security.

The package includes CustomX, the launcher, the dispatcher bootloader and the new partition table. Your own OEM firmware stays at its original flash address, along with your settings and factory assets. No donor image, MAC registration or separate download is needed.

1. Open the installer, confirm the model and follow the illustrated BOOT preparation steps. Disconnect power and USB before fitting the jumper.
2. Select your USB port. Keep the default backup and full verification enabled for a first installation. Store the backup on your computer.
3. Review the proposed writes and confirm. The installer writes and verifies both applications before switching the partition table and bootloader.
4. After verification, unplug power and USB, remove the jumper, then reconnect power. The launcher offers Hanboost and CustomX.

If installation is interrupted, keep the backup and use the wizard’s **resume** option with that same unit. The installer refuses an unrecognized stock image or occupied space needed for the new layout. You can run `CustomX-H35-First-Install.exe --check` offline to check the packaged files.


## Optional touchscreen

The panel connects directly to the running T1 firmware over Wi-Fi. On OEM 1.0.6 it presents supported TF jobs from the card’s root directory. With CustomX, it can also browse folders and copy a project from its own card to the card in the engraver. Available controls follow the connected firmware.

The display download is a **merged image for the display board only**, programmed at offset 0x0. Check the LCD controller and flash size before choosing the image. Select the display’s USB port and disconnect the engraver from USB while programming the display. After startup, use the Wi-Fi page to select the T1 network.

## Testing and feedback

This is a hardware preview. The earlier launcher update was written and read back on the development H35. The public first-install build is undergoing hardware testing. In a separate QEMU startup check the dispatcher loaded the launcher, then the emulated ESP32 reset during radio initialization. The Wi-Fi startup and physical engraving tests for this package remain open. Its home-network access logic and file-transfer retries have also been tested offline. Physical engraving quality and compatibility on other machines are still being evaluated.

[Report an issue](https://github.com/AlphaStudioDE/T1-CustomX-FW/issues) with your T1 model, firmware version, display revision if applicable, and what you saw. Please remove Wi-Fi credentials and device identifiers from logs and screenshots.

The touchscreen uses [LVGL](https://github.com/lvgl/lvgl), [LovyanGFX](https://github.com/lovyan03/LovyanGFX) and [Arduino-ESP32](https://github.com/espressif/arduino-esp32). The launcher is built with [ESP-IDF](https://github.com/espressif/esp-idf).
