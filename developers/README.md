# Integrate the CustomX native engine

This guide covers **LS1 version 1** on the T1 Pro H35 with **CustomX Preview 6**. An application can submit absolute motion records directly to the controller, display device-reported progress, and operate a prepared job without a GRBL parser. Firmware discovery matters: the same machine can boot Hanboost OEM, the launcher, or CustomX.

| What your application does | Integration path |
| --- | --- |
| Converts artwork or CAM output into native motion records | [USB native job protocol](native-jobs.md). Encode, stage, verify and control a complete job. |
| Adds BeamMap, live tracking, raster jobs, health counters or job recovery | [Preview 6 LS1 extensions](studio-extensions.md). Check each capability before using it. |
| Manages engraving files on the T1 card over Wi-Fi | [HTTP file and job API](wifi-and-card.md). Upload, browse, prepare, preview and control a file using the controller's importer. |
| Acts as a dedicated companion display | [Screen socket and TF cursor](wifi-and-card.md#dedicated-screen-socket). Use the advertised panel features. |
| Needs a known-good exchange for a new implementation | [Runnable Python example](ls1_example.py) and [captured simulator transcript](simulator-session.txt), including binary batches, checksum, pause, resume and completion. |

[Read H35 inputs and detect feature support](native-jobs.md#read-h35-inputs). Older builds and the host simulator can lack this optional report.

## Run the example

Download the [Windows x64 protocol simulator](https://github.com/AlphaStudioDE/T1-CustomX-FW/releases/download/preview-6/CustomX-Protocol-Simulator-Windows-x64.exe). Place it next to the example and run:

```powershell
python ls1_example.py --sim .\CustomX-Protocol-Simulator-Windows-x64.exe
```

This uses Python 3 and a fresh temporary job directory. Nine zero-power records exercise two batches and the full job lifecycle. The simulator reads stdin and writes replies to stdout. Run `python check-simulator.py ./CustomX-Protocol-Simulator-Windows-x64.exe` for additional checks covering duplicate and conflicting records, skipped indices, resumed uploads and stale job IDs. Only the simulator understands `SIM ADVANCE`. The simulator covers the native job protocol. Use it for transfers and lifecycle checks. H35-specific telemetry requires the controller or its QEMU test environment.

For a **read-only connection check** on a running CustomX controller, use one of:

```text
python -m pip install pyserial
python ls1_example.py --usb COM8
python ls1_example.py --usb /dev/ttyUSB0
python ls1_example.py --wifi 192.168.4.1
```

Choose the port assigned by the OS (on macOS typically `/dev/cu.*`), or the actual device IPv4 address. Only USB needs pyserial. The physical-device example sends HELLO, FEATURES and STATUS LIVE. Native records and execution in the example are confined to the simulator.

## Discovery and ownership

1. Open a single request/response session on the chosen transport. Send `LS1 HELLO`. Accept exactly the version and identity in `LS1 OK HELLO 1 CustomX <0|1>`. The last flag says an executor is present. Establishing identity grants no motion or job readiness.
2. Request `LS1 FEATURES`. Parse the space-separated capability tokens as a set; ignore unknown additions. `STORAGE` is probed dynamically. Recheck features after media or connection changes. On a timeout, OEM banner, unsupported version or launcher page, leave CustomX controls unavailable.
3. Read `LS1 STATUS LIVE`, recover the current job ID, and derive the UI from the reported state. Keep one outstanding request. Use a single application/controller job owner; an upload cursor is shared on the device.
4. Choose the transport for the operation. For example, the network interface can advertise core features but only dispatches its panel command subset. Sending native BATCH records requires the USB command channel. A client planning a hardware job must also establish applicable dimensions, feed and power ceilings and a verified origin. Keep homing, start and resume explicit user actions.

## Compatibility checks for your app

- Match the example's two batch payloads, CRC and acknowledgement indices byte for byte.
- Drop an upload acknowledgement, reconnect, repeat BEGIN with identical metadata and continue at the returned record index. Test a conflicting retry, skipped index, truncated record and incorrect whole-job CRC.
- Test startup with no device, with OEM selected, with storage unavailable and with a different job already present. A disconnected UI must stop offering actions until it reconciles fresh device state.
- Exercise pause near completion, reconnect while paused, cancellation, controller restart and `interrupted`. A successful send or 100% file transfer is a different event from job completion.
- Test hardware-specific features separately on the supported firmware/board. The included transcript comes from the released simulator; screen/HTTP behavior below is documented from the H35 implementation.
