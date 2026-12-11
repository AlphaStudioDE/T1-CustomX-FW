# T1 CustomX FW

**CustomX is optional firmware for the Hanboost T1 Pro H35.** It runs alongside the factory firmware, so you can choose either one when you turn on the engraver. The current hardware preview targets the 8 MiB H35 with stock OEM 1.0.6.

## What CustomX adds

- **Firmware choice at startup.** The independent launcher lets you switch between CustomX and Hanboost. Leave it alone and it starts your last choice after the countdown.
- **Two extra laser power profiles.** SmoothStep adjusts power at each motor step during acceleration. BeamSmooth gradually reduces power during braking, by up to 15% of the calculated M4 power. Standard M4 remains available.
- **A toolpath preview before engraving.** See where the design sits on the 55 × 55 mm bed. Keep the file coordinates or place the design using its center or a corner.
- **Resumable transfers to the T1 card.** Send G-code from your browser in small chunks. After an interrupted transfer, the client can continue from the last saved offset. You choose when to start the job.
- **Folder browsing on the optional touchscreen.** With OEM 1.0.6 the panel offers files from the card’s root. With CustomX you can open subfolders, select a job there, or copy a file from the screen’s own card to the T1.
- **Wi-Fi profiles with priorities.** Keep the device hotspot available while connected to home Wi-Fi. Reorder saved networks, connect to one manually, or update its password in the web panel.

[Download the preview for Windows, Linux or macOS](https://github.com/AlphaStudioDE/T1-CustomX-FW/releases/tag/preview-3)
