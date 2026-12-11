# T1 CustomX FW

**CustomX is experimental firmware for the Hanboost T1 Pro H35.** It runs engraving jobs from the T1’s own TF (microSD) card. A local web panel handles files and settings, and an optional touchscreen lets you work at the machine.

[Download the Windows USB installer](https://github.com/AlphaStudioDE/T1-CustomX-FW/releases/tag/preview-2) · [Download preview components](https://github.com/AlphaStudioDE/T1-CustomX-FW/releases/tag/preview-1)

## What can I install today?

| Component | Intended hardware | Availability |
| --- | --- | --- |
| CustomX controller firmware | Hanboost T1 Pro H35, 8 MiB | In hardware testing. The current controller build is paired to the development unit. A general first-install package is pending. |
| CustomX protocol simulator | Windows x64 | Offline command-line build for exploring the controller protocol without a machine. |
| CustomX Launcher | T1 Pro H35 already using the CustomX dual-slot layout | Compiled launcher application for an existing installation. |
| Touchscreen panel | ESP32-2432S028 with classic ESP32, 4 MiB flash and ST7789 display | Standalone display firmware. Works over Wi-Fi with supported features of OEM 1.0.6 or CustomX. |

**For a stock T1 Pro, start with the touchscreen.** It can be used with the factory firmware. Installing the launcher alone on a stock controller will not create the required partitions. The standard T1 and other board revisions have not been qualified for this release.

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

### Windows USB installer

Download **CustomX-H35-Public-Setup.exe** from [Hardware preview 2](https://github.com/AlphaStudioDE/T1-CustomX-FW/releases/tag/preview-2). Launch the wizard, follow the illustrated BOOT preparation steps and select the engraver’s USB port. The connection check verifies the ESP32, flash type, installed partition layout and OEM 1.0.6 application before enabling a launcher update. Choose backup and verification options, then confirm the write. You can run the packaged self-check offline with `CustomX-H35-Public-Setup.exe --check`.

The public download updates the launcher on an already provisioned H35. A stock partition layout is rejected. For the development unit, dropping its separately supplied, matching 8 MiB kit onto the EXE opens the full-install wizard. That mode verifies the image digest and the connected unit before writing.

## Optional touchscreen

The panel connects directly to the running T1 firmware over Wi-Fi. On OEM 1.0.6 it presents supported TF jobs from the card’s root directory. With CustomX, it can also browse folders and copy a project from its own card to the card in the engraver. Available controls follow the connected firmware.

The display download is a **merged image for the display board only**, programmed at offset 0x0. Check the LCD controller and flash size before choosing the image. Select the display’s USB port and disconnect the engraver from USB while programming the display. After startup, use the Wi-Fi page to select the T1 network.

## Testing and feedback

This is a hardware preview. The launcher update has been written and read back on the development H35. Its home-network access logic and file-transfer retries have also been tested offline. Physical engraving quality and compatibility on other machines are still being evaluated.

[Report an issue](https://github.com/AlphaStudioDE/T1-CustomX-FW/issues) with your T1 model, firmware version, display revision if applicable, and what you saw. Please remove Wi-Fi credentials and device identifiers from logs and screenshots.

The touchscreen uses [LVGL](https://github.com/lvgl/lvgl), [LovyanGFX](https://github.com/lovyan03/LovyanGFX) and [Arduino-ESP32](https://github.com/espressif/arduino-esp32). The launcher is built with [ESP-IDF](https://github.com/espressif/esp-idf).
