# CustomX Preview 6 extensions for LS1

Start with [USB framing and native jobs](native-jobs.md). These optional extensions work with the H35 application and the Laser Studio 0.108.0 USB adapter, including the FreedomSlicer module. The base LS1 version and existing FEATURES, STATUS, STATUS LIVE, RECORD and BATCH formats are unchanged. Probe each capability separately after identifying CustomX. An older build or simulator may lack an extension. Send these commands only to CustomX.

## BeamMap and power profiles

In Idle or Ready with the H35 slot active and the operation gate free, `LS1 BEAMMAP` returns `LS1 OK BEAMMAP H35 1 <profile>`. The values are `standard`, `smoothstep`, `beamsmooth`, `adaptive` and `legacy-half`. The query is read-only. The host generates its maps offline from the final LS1 records. It compares the first four profiles. The legacy mode remains available for compatibility.

The separate compatibility command `$CX/M4_PROFILE=ADAPTIVE` selects the optional adaptive curve. Standard M4 remains the default. Adaptive scales the braking correction using junction geometry, the following segment length and braking distance relative to step pitch. It retains the 15% reduction ceiling. It does not impose a fixed power cut on an entire job.

The V1 model uses 55 × 55 mm, 106.66 steps/mm, a 4 MHz timebase, a 4,000-tick PWM period, nominal X/Y acceleration of 200/100 mm/s² and the H35 application feed limit of 1,000 mm/min. BeamMap accumulates high ticks at pulse endpoints in 0.1 mm cells. Its initial phase of 2,000 ticks is from the virtual home fixture. It does not read an oscillator, detect lost steps or measure optical power.

SmartScan and SmartHeat select paths in the editor. Precision Engine works on the final LS1 conversion. They use the existing record format unless the user also enables Raster Engine. No controller-side object or layer metadata is required.

## Live Engraving

```text
LS1 TRACE
LS1 OK TRACE <state> <completed> <total> <in_flight> <id_hex> <x_steps> <y_steps> <power> <feed>
```

The first five fields match the live status response. The ID is the hex encoding of the ASCII identifier, or `-` when absent. Step coordinates are commanded positions. Power is the last issued sample in the range 0–1000 and feed is commanded mm/min. Both are zero outside Running and Pausing. This snapshot does not poll the journal. The desktop adapter falls back to status-only monitoring when the extension is unavailable.

The host binds a monitor to the regenerated job identity and total count. Reattachment sends no upload or start. It uses local record-to-path indices for the layer, pass and drawing. The Laser Studio time estimate starts at the last completed block and excludes communications, holds and manual tuning.

## Raster Engine V1

Query `LS1 RASTER` before `BEGIN` if any record requires raster framing. Require `LS1 OK RASTER V1 18`. An unsupported response cancels that transfer before staging. Ordinary jobs do not require this capability.

```text
LS1 RASTER <index> <axis> <fixed_um> <feed> <payload>
LS1 OK RASTER <next_index>
```

- Index is the zero-based logical record position. Axis X varies X and fixes Y. Axis Y varies Y and fixes X. Feed and fixed coordinate are decimal.
- The payload concatenates 1–18 eight-digit hexadecimal words. Each word has four digits of absolute position in µm followed by four digits of S. Coordinates range from 0 to 55,000 and S from 0 to 1,000. The receiver enforces the active limits.
- Each endpoint expands to a canonical 14-byte record for storage and CRC. The little-endian power field is `S | 0xC000`, including for S0. Only RASTER supplies the new marker. The generic BATCH limit remains six. Retry offsets count expanded records, even in a partially acknowledged row.
- The planner may carry velocity through power changes for adjacent marked, collinear, same-direction axis segments. Zero power remains dark. Turns, reversals and ordinary moves retain their junction checks.
- Compact framing reduces transfer bytes. It does not increase the maximum logical block count or available file storage.

## Confirmed Job Recovery

The desktop job ID hashes the UTF-8 result of `JSON.stringify(prepared)` with the suffix `/H35/M4/<profile>` when the profile is known. The untagged legacy ID is also recognized. Its original profile is unknown and the review warns about standard M4. The record CRC remains independent of the host identifier.

```text
LS1 RECOVERINFO <id> <crc>
LS1 OK RECOVERINFO <sequence> <completed> <total> <stride>
LS1 REBUILD <id> <crc> <sequence> <first> <new_id> [<mode>] CONFIRM
LS1 OK REBUILD
LS1 REWORKINFO
LS1 OK REWORKINFO <original_id_hex> <sequence> <first> <original_total>
```

1. The original must be Interrupted with matching ID, CRC, committed contents, total and interrupted journal entry. An active transfer, invalid journal or an already completed job prevents recovery. Querying alone prepares nothing.
2. The operator reviews the uncertain interval. Laser Studio numbers blocks from 1. On the wire `first` is zero-based, from 0 through `min(total - 1, completed + stride)`. Read the reported stride for this job. No exact stopping point inside the window is assumed.
3. Rebuilding verifies the original again, requires the current sequence and a different ID, invalidates the origin and prepares an in-memory view. The host derives the child ID as the lowercase SHA-256 hex of the ASCII string `<id>/<sequence>/<first>/rework`. It supplies M, S, B, A or L for Standard, SmoothStep, BeamSmooth, Adaptive or LegacyHalf. An omitted mode means Standard. Laser Studio checks the resulting mode with `BEAMMAP`.
4. The original file stays intact. For nonzero `first`, one unpowered, non-raster approach to the preceding endpoint comes before the suffix. The new count is `total - first + (first > 0 ? 1 : 0)`. Durable progress is translated back to parent indices. The approach does not count as a completed engraving block.
5. The separate `LS1 REHOME <new_id> CONFIRM` is a motion request. The controller checks the slot, engine, identity, gate and homing result. The host then verifies `HOMEORIGIN`. A separate confirmed start is still required. A fresh monitor attached to a prepared child must establish the reference again. Never infer material alignment from a valid machine origin.

An interrupted original cannot be started directly. Neither reviewing nor rebuilding requests movement. Recovery was tested in the emulator. Physical alignment still requires operator verification.

## Machine Health V1

`LS1 HEALTH` returns `LS1 OK HEALTH 1` followed by 20 unsigned decimal integers in the following order.

| Positions (1-based) | Values |
| --- | --- |
| 1–5 | successful homes, home errors, alarms, tilt protection stops, completed jobs |
| 6–8 | job motion ms, ms at nonzero commanded PWM, full-power equivalent ms |
| 9–14 | X steps, active ms, seek µs, last slow latch steps, lowest and highest successful latch counts |
| 15–20 | Same fields for Y |

The equivalent time is the sum of interval ticks multiplied by S, divided by 4,000,000. It differs from BeamMap's phased high time. Seek depends on where homing started. Latch extrema are meaningful only after a successful home. Counters live in RAM and reset at boot. Laser Studio stores up to 20 snapshots locally per board, without writing the history to the controller.
