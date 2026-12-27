# Native jobs over USB

## Transport and capability probes

Use the running firmware's USB serial port at **115200, 8N1**, no flow control. Send one printable ASCII request (up to 192 bytes) followed by LF. CRLF is accepted. Buffer arbitrary serial fragments up to the reply LF, strip a trailing CR, skip startup logs and the unsolicited `LS1 READY ...` banner, and match the response to the pending command. Apply a timeout; a timeout after a write leaves its outcome unknown. The example uses the normal application port, without a BOOT jumper.

| Request | Reply after `LS1 OK` |
| --- | --- |
| `LS1 HELLO` | `HELLO 1 CustomX <control>` |
| `LS1 FEATURES` | `FEATURES BATCH6 [STORAGE] [IMPORTGCODE] [TFIMPORT] [CONTROL] [TFJOB] ...` |
| `LS1 MODULE` | `MODULE <profile> <max_s>` or `MODULE unknown 0`. The profile is a declaration, not a head identification measurement. |
| `LS1 LIMITS` | `LIMITS <width_um> <height_um> <max_feed_mm_min> <max_s> <max_blocks>` or `LIMITS unknown`. Treat unknown bounds as unavailable for automatic hardware execution. |
| `LS1 POWERMODES` | `POWERMODES M3 M4`. Check before encoding dynamic-power records. |
| `LS1 SAFETY` | `SAFETY unknown` or `SAFETY <required> <fresh> <clear> <tripped> <latched> <ready>`. First four fields are decimal masks (bit 0 cover, 1 tilt, 2 flame, 3 emergency stop). Unknown conveys no assurance about physical inputs. |
| `LS1 HOMEORIGIN` (H35) | `HOMEORIGIN 0 0 <epoch>` or `LS1 ERR origin-unknown`. Use the operator's positioning interface to establish the origin before starting. The panel's native Home action is documented in the Wi-Fi reference. |

See [Preview 6 extensions](studio-extensions.md) for BEAMMAP, TRACE, HEALTH, RASTER and confirmed recovery. Discover them individually after HELLO.

## Read H35 inputs

On CustomX Preview 5 and later, query `LS1 INPUTS` once the controller is idle and free. It leaves the card and the selected file alone. A session that reports the command as unsupported can continue with the older diagnostics. A busy response does not imply missing hardware.

```text
> LS1 INPUTS
< LS1 OK INPUTS 0 0 absent 0 -
```

Read the fields after `INPUTS` in this order.

| Field | Values |
| --- | --- |
| X and Y switches | Each is 1 when pressed, 0 when released. These are logical states. The older `LIMITINPUTS` command returns electrical levels. |
| TF card | `absent`, `detected` or `mounted`. Only the last one indicates an existing mount for the current insertion. Check the selected file separately. |
| Retained reference | 1 when a homed reference remains valid and both switches are released. Keep the normal origin checks before starting. |
| Acceleration | Three signed 16-bit raw values in X/Y/Z order or a single `-` for no usable sample from the last 100 ms. These values do not guarantee safe operation. |

The combined report is diagnostic only. It never authorizes an automatic start. In the separate GRBL mode, `?` distinguishes deceleration (`Hold:1`) from paused (`Hold:0`) and reports active switches in `Pn`. While idle, `$$` reads 13 settings and `[ESP200]` checks card status. Use LS1 for native jobs.

## Encode a toolpath

Emit one record per straight segment, in travel order. Each record describes its **absolute endpoint**, segment feed and segment power. Convert millimetres to integer micrometres before encoding; (0,0) is the homed work origin, +X right, +Y up. Flip Y once when converting a top-left screen coordinate system. The H35 work area is 55 × 55 mm. Include travel segments at zero power. Subdivide curves into straight segments within your application's tolerance and the negotiated record limit.

| Byte offset | Encoding (little-endian) | Field |
| --- | --- | --- |
| 0 | int32 | X endpoint in µm, within the work area |
| 4 | int32 | Y endpoint in µm, within the work area |
| 8 | uint32 | Feed in mm/min, positive and within limits |
| 12 | uint16 | Bits 0–9: power 0–1000, bounded by max_s. Bit 15: dynamic M4 when set, constant M3 when clear. Set bits 10–14 to zero for ordinary records. Only [Raster Engine V1](studio-extensions.md#raster-engine-v1) uses bit 14 in the canonical CRC record. |

Use exactly **14 bytes**, without struct alignment or padding. Whole-job CRC is reflected IEEE CRC-32 over all canonical records concatenated in order (`zlib.crc32`, eight hex digits on the wire). Exclude headers, ASCII hex, indices and line terminators. For (1000, 1000, 600, 0) the bytes are `e8030000e8030000580200000000`. The [nine-record vector](simulator-session.txt) has CRC `F67086DC`. SmoothStep and BeamSmooth are controller-side profile choices; the record format has only the documented M4 bit.

## Stage and verify

Use a fresh ID consisting of 1–64 ASCII letters, digits, dot, underscore or hyphen. Persist the ID, exact encoded records, count and CRC on the host if the upload should survive an application restart. Query status first; do not silently replace another job.

| Request | Expected result |
| --- | --- |
| `LS1 BEGIN <id> <count> <crc8hex>` | `LS1 OK BEGIN <received>`. Resume the **identical** job from this zero-based next record index. |
| `LS1 BATCH <index> <hex>` | `LS1 OK BATCH <received>`. Send 1–6 concatenated records encoded as hex when BATCH6 is advertised. |
| `LS1 RECORD <index> <x_um> <y_um> <feed> <power> [D]` | `LS1 OK RECORD <received>`. Decimal fields, optional literal D for M4. Same CRC representation as BATCH. |
| `LS1 COMMIT` | `LS1 OK COMMIT`. Validates the complete upload and transitions to ready. |
| `LS1 VERIFY <id> <crc8hex>` | `LS1 OK VERIFY` after readback of committed job and metadata. |
| `LS1 ABORT` | `LS1 OK ABORT`. Discards an unfinished upload. |

Advance only after the acknowledged index matches the next expected index. An identical overlapping retry is accepted. On disconnection during transfer, reconnect and reconcile with STATUS and BEGIN. After a lost COMMIT reply, inspect state and VERIFY a matching committed job first. Never retry a physical action solely because its reply timed out.

## Monitor and operate a job

```text
LS1 OK STATUS <state> <completed> <total> <in_flight> <job_id_hex>
```

That is the response to `LS1 STATUS LIVE`. Empty ID is `-`; otherwise hex-decode the ASCII bytes before passing the ID to a command. Counts are blocks; in_flight is 0 or 1. Show percentage only when total is positive. Full `LS1 STATUS` appends durable sequence, durable completed count, durable state, interrupted flag and durable ID in that order. Missing journal data is `0 0 none 0 -`. The journal count can lag live progress. Poll LIVE during execution.

| Observed state | Operator action and expected transition |
| --- | --- |
| idle | Stage or import a job; COMMIT or successful import yields ready. |
| ready | `LS1 START <id>` after explicit confirmation and verified positioning. Poll for running or terminal state. |
| running | `LS1 PAUSE <id>` requests hold. `pausing` can be transient. |
| paused | `LS1 RESUME <id>` after confirmation. |
| running / paused | `LS1 CANCEL <id>`; reconcile with fresh status. |
| ready / interrupted / complete | `LS1 CLEAR JOB <id>` releases the matching job on explicit discard. `LS1 CLEAR` is idle-only cleanup. |
| fault / interrupted | Surface the device state and require operator recovery. After reboot, never infer a safe resume position from the completed count. |

Control acknowledgements are `LS1 OK START|PAUSE|RESUME|CANCEL|CLEAR` (one verb per reply). Always use the job-specific forms in an app. A successful pause acknowledgement can precede physical stop; present Resume only after confirmed paused. Completion requires the device's terminal state.

## Errors

An error reply is `LS1 ERR <reason> [detail]`. Preserve the original reply in diagnostics. Handle `frame/protocol/syntax/unsupported` as incompatible input, `invalid/sequence/checksum/incomplete` by reconciling metadata and upload position, `storage` by checking media/space and rescanning with BEGIN, and `state/busy/job-mismatch` by reading fresh status. Report `fault/unavailable` to the operator. File import may return `gcode <line>`. Unknown errors should leave execution controls disabled until the state is known.
