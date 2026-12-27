# CustomX touchscreen for the Hanboost T1 Pro

Use the **2.8-inch ESP32 touchscreen** to pick a file from the engraver’s microSD (TF) card, check its position on the 55 × 55 mm bed and follow the job without a computer. The screen connects over Wi-Fi and detects whether the engraver is running **Hanboost OEM 1.0.6** or **CustomX**.

[Download the screen firmware (.bin)](https://github.com/AlphaStudioDE/T1-CustomX-FW/releases/download/preview-6/CustomX-Screen-ESP32-2432S028-ST7789.bin) · [Screen gallery](#screen-gallery) · [Checksum](SHA256SUMS.txt) · [Install](#install-the-screen-firmware) · [Use the screen](#use-the-screen)

This build accompanies **CustomX Preview 6**. It is a combined image for the ST7789 display only. The T1 installer leaves your display untouched.

## Screen gallery

These are offline captures of the panel’s own 320 × 240 interface. The network names, star design and job progress are sample data.

| 1 · Connect to the T1 | 2 · Choose a file |
| --- | --- |
| ![Wi-Fi network list with the CustomX hotspot as the first entry](images/networks.png) | ![CustomX home screen at the card root, waiting for a file selection](images/home.png) |
| On the Wi-Fi page, open the scan results and tap your engraver’s network. The last six characters of the CustomX network name vary by unit. | The Home tab shows the detected firmware and the current folder. Here, `/` is the root of the T1 card. Tap the circular arrows to refresh the file list. |

| 3 · Check the design | 4 · Follow the job |
| --- | --- |
| ![Star toolpath on the 55 × 55 mm bed with engraved dimensions, peak power and maximum feed](images/preview.png) | ![Running job at 37 percent with Pause and Stop controls](images/progress.png) |
| The grid shows where the design sits on the bed. The example star occupies **30.4 × 28.9 mm**. Check its position, dimensions, peak power and feed before tapping the triangular Start button. | With CustomX, **37%** means 37% of the motion blocks have completed. The two bars pause the job; the square opens the stop confirmation. |

### Prepare and Job tools

There are two gear icons on the CustomX Home screen. The **gear inside the file card**, beside the file controls, opens **Prepare**. The **gear at the top right**, beside the piece count, opens **Job tools**.

| Prepare | Job tools · first page |
| --- | --- |
| ![Prepare with Homing, Framing, placement and material test buttons](images/prepare-menu.png) | ![Job tools with Recent files, Favorite files, Batch counter and Place next file](images/job-tools.png) |
| **CustomX only.** With the T1 idle, tap **Homing** or **Framing**, then tap the checkmark to confirm. Framing homes first and traces all four edges with the beam. The bottom arrow opens placement; the pencil opens the material test. | **CustomX and OEM.** Tap **Recent files**, **Favorite files** or **Batch counter**. File shortcuts are available while browsing. **Place next file** is an additional CustomX option. |

![Second page of Job tools with Material test](images/job-tools-next.png)

**CustomX only.** Tap the bottom-right arrow to reach page **2 / 2**, then **Material test** to prepare a test line or three patches for preview. Starting the test is a separate action. OEM 1.0.6 has no material-test entry on this panel.

### Copy a file from the screen card to the T1 card

Insert both cards and leave CustomX idle. The example uses a file named `star.nc` on the **screen’s** card. These offline views illustrate the copy workflow with sample data.

| 1 · Choose the source | 2 · Pick the file |
| --- | --- |
| ![Files menu with Copy from screen card below Browse T1 card](images/files-menu.png) | ![Screen TF card showing a designs folder and star.nc](images/screen-card.png) |
| **CustomX only.** On Home, refresh the T1 file list and tap its **list icon** when available. Choose **Copy from screen card**. OEM offers T1 card browsing but has no copy entry. | **CustomX only.** Under **Screen TF card**, tap a folder to enter it, or tap **star.nc** to select the file. |

| 3 · Confirm the destination | 4 · Check the result |
| --- | --- |
| ![star.nc selected with Copy to T1 card and Cancel actions](images/copy-confirm.png) | ![Copy to T1 result showing Saved on T1 card](images/copy-done.png) |
| **CustomX only.** Check the filename at the top, then tap **Copy to T1 card**. **Cancel** returns without copying. | **CustomX only.** Wait for **Saved on T1 card**, then tap **×**. Open **Files → Browse T1 card**, refresh the root listing and select the copied file to preview it. Copying leaves the job unstarted. |

## Check the display board

| Part | Supported by this image |
| --- | --- |
| Board | ESP32-2432S028, classic ESP32, 4 MiB flash |
| Display | ST7789, 320 × 240 landscape, XPT2046 resistive touch |
| Project hardware | Dual-USB board, display marked TPM408-2.8. The ST7789 profile produced a working picture and touch on this unit. |
| Connection | USB for screen power and programming; Wi-Fi from the screen to the running T1 |
| Optional | A speaker for job alerts and a card in the screen to copy files to CustomX |

Check the LCD controller as well as the board number. Some ESP32-2432S028 boards have an ILI9341 display. This download targets ST7789. It also requires a classic ESP32; ESP32-S3 is a different target.

## Install the screen firmware

1. **Connect only the display board to the computer** with a USB data cable. Disconnect the engraver from the computer while selecting the port. The T1 can keep its existing firmware. The procedure below replaces the software on the **screen**.
2. Download the BIN above and open a terminal in its folder. Install esptool 5 in a Python virtual environment. On Windows PowerShell:

   ```powershell
   py -m venv .screen-tools
   .\.screen-tools\Scripts\python.exe -m pip install "esptool>=5,<6"
   .\.screen-tools\Scripts\python.exe -m serial.tools.list_ports -v
   ```

   On Linux or macOS:

   ```sh
   python3 -m venv .screen-tools
   .screen-tools/bin/python -m pip install 'esptool>=5,<6'
   .screen-tools/bin/python -m serial.tools.list_ports -v
   ```

3. Find the port that appears when you connect the screen. Common examples are `COM8`, `/dev/ttyUSB0` and `/dev/cu.usbserial-…`. Close any serial monitor using it. Hold **BOOT** on the display board, press and release **EN/RESET**, then release **BOOT**.
4. Write the **single merged BIN at offset 0x0**. Substitute the screen’s actual port in the command for your system.

   ```powershell
   .\.screen-tools\Scripts\python.exe -m esptool --chip esp32 --port COM8 --baud 115200 write-flash 0x0 CustomX-Screen-ESP32-2432S028-ST7789.bin
   ```

   ```sh
   .screen-tools/bin/python -m esptool --chip esp32 --port /dev/ttyUSB0 --baud 115200 write-flash 0x0 CustomX-Screen-ESP32-2432S028-ST7789.bin
   ```

5. Wait for successful flash verification. If the panel stays in download mode, press **EN/RESET** once with BOOT released. Check that the navigation icons are legible and that tapping the Wi-Fi and speaker icons opens the corresponding pages.

The [BIN in this folder](CustomX-Screen-ESP32-2432S028-ST7789.bin) is the same **1,360,064-byte** image as the release download. To check a download on Windows, use `Get-FileHash .\CustomX-Screen-ESP32-2432S028-ST7789.bin` and compare the SHA-256 with the checksum above. On Linux use `sha256sum -c SHA256SUMS.txt`; on macOS use `shasum -a 256 -c SHA256SUMS.txt` with both files in the same folder. [Espressif’s esptool command reference](https://docs.espressif.com/projects/esptool/en/latest/esp32/esptool/basic-commands.html)

## Connect to the T1

1. Boot the firmware you intend to use on the engraver. If you have the CustomX Launcher, select **CustomX** or **Hanboost** and wait for that firmware’s hotspot.
2. Tap the **Wi-Fi icon** on the left rail. Scan, open the network list and choose your T1. You can also enter its network name manually.
3. For **CustomX**, choose `CustomX-T1-XXXXXX`. The screen fills in the default password `12345678`. For **OEM**, choose the engraver’s Hanboost network and use its configured password if required.
4. Tap the connect icon below the password. Open **Home** to see the identified firmware and available controls. The screen remembers the last network that accepted a controller connection.

The screen connects to the Wi-Fi gateway on TCP port 8080. Join the **running engraver’s hotspot** for this release. On a home network the gateway is usually the router; the separate `CustomX-Launcher-…` network serves the boot menu.

## Use the screen

| Task | Hanboost OEM 1.0.6 | CustomX |
| --- | --- | --- |
| Pick a job | Open a file from the root of the T1 card. | Browse folders and use the parent entry to go back. |
| Check a design | The panel reads the selected file for its preview. | The panel requests the prepared toolpath from the controller. |
| Follow a job | Progress is the file percentage reported by OEM. It can reach 100% while the machine finishes buffered work. | Progress counts completed motion blocks. |
| Copy from the screen’s card | — | **Files → Copy from screen card** when the controller advertises transfer support. |
| Placement, material test and overrides | — | Under **Job tools**, when supported by the running firmware and job state. |

**Open and run a file.** Insert a TF card containing a nonempty `.nc`, `.gc` or `.gcode` file into the **T1**. On Home, open the file picker and choose the file. On CustomX, use **Prepare** if offered. Inspect the preview against the full 55 × 55 mm work area before selecting **Start**. Preparation and file copying leave starting the job to the operator.

**Pause, resume or stop.** Use the job action on Home. After requesting a pause, wait until the controller reports a held or paused state before resuming. Confirm Stop when prompted. After loss of Wi-Fi, reconnect and check the current state; reconnecting does not automatically resume a job.

**Position a job with CustomX.** Under **Prepare**, Homing establishes the origin; Framing homes first and traces the boundaries. These actions can move the machine, and framing uses the beam. In **Job tools → Place next file**, choose file coordinates, center or a corner, then set the target X/Y. Review the resulting preview before starting.

**Copy a file between the two cards.** With CustomX idle and both cards inserted, open **Files → Copy from screen card**, browse to the source file, then choose **Copy to T1 card**. Wait for **Saved on T1 card**. Open **Browse T1 card** and select the copied file from the root. The transfer uses 4 KiB chunks. Use a new filename if one already exists on the T1.

**Manage files and batches.** Use Recent files to reopen a design or add it to Favorites. Use the trash action to delete the selected file from the T1 card and confirm its name. **Job tools → Batch counter** lets you set a piece target, count without a target, or reset the count. With a compatible CustomX build, **Material test** prepares a line or three patches; **Speed and power** adjusts an active job relative to the file settings.

**Sound.** Tap the speaker icon on the left rail to toggle notifications for start, pause, stop, finish and error. The screen saves the choice across restarts.

## If something looks wrong

| Symptom | What to check |
| --- | --- |
| No port or esptool stays on Connecting | Check the data cable, close the serial monitor, identify the screen’s port again and repeat the BOOT/RESET sequence. On Linux, check serial-port permissions. |
| Backlight comes on but the image is white, scrambled or offset | Recheck the LCD revision and that the merged ST7789 screen BIN was written at 0x0. |
| Wi-Fi joins but Home has no controller | Check which firmware is running and select its hotspot. A connection to the launcher or home router does not identify a T1 controller. |
| File list is empty | Check the card in the engraver, the file extension and file size. For OEM place the file in the root. |
| An expected control is missing | Check firmware identification and job state. Copy and advanced job tools require a compatible CustomX controller build. |
