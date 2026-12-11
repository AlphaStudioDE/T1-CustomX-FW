# Wi-Fi, removable TF and companion apps

Boot **CustomX** first. Its browser panel and the independent launcher can use the same hotspot IP at different times. Identify the running application with HELLO. Use the T1's current numeric IPv4 address (hotspot default 192.168.4.1, or its assigned home-network address) and HTTP port 80. The API is intended for a trusted local network. The required action header is a protocol marker, not a user credential.

## Browser / desktop HTTP

POST a single ASCII command as the raw body of `/device/command`, without a newline, JSON or URL encoding. Send `X-CustomX-Action: device`. Use the numeric device IP as the HTTP Host. A browser app served by the T1 can use a relative URL. An app hosted on a different origin should use its own native/local transport; do not assume cross-origin browser support.

```sh
curl -sS -H 'X-CustomX-Action: device' --data-binary 'LS1 HELLO' http://192.168.4.1/device/command
```

Check both the HTTP status and body. A device error normally gives 409 with `LS1 ERR ...`; 400 can mean invalid framing or unsupported HTTP command, and 403 can mean a missing action header or unexpected Host. Responses are text. The HTTP command limit is 2200 bytes. USB limits and the binary upload endpoint are separate.

### Browse, preview and control

| Command body | Response and app behavior |
| --- | --- |
| `LS1 HELLO`, `LS1 FEATURES`, `LS1 STATUS LIVE` | Same discovery and live-state prefix as USB. Running/paused status can append `TUNE <feed_pct> <power_pct>`. Parse optional suffixes separately. |
| `WEB LIST - 0` | Root listing. Each line is `D <name_hex>` or `F <name_hex>`, then `END` or `MORE <next>`. Use the supplied index for pagination. |
| `WEB LIST <path_hex> <index>` | List a subfolder. Hex-encode UTF-8 bytes of its root-relative path with slash separators. List entries contain names, not absolute paths. On card change, restart at root. |
| `WEB PREPARE <path_hex> [<anchor> <x_um> <y_um>]` | Returns `LS1 OK TF PREPARE <id> <blocks>`. The controller creates a tf-web- ID. Store it and check STATUS LIVE for ready. Optional placement uses JOBTOOLS1: 0 center, 1 bottom left, 2 bottom right, 3 top left, 4 top right. |
| `LS1 PREVIEW <id> <first>` | With SCREENPREVIEW, while ready: `LS1 PREVIEW <id> <first> <x_um>,<y_um>,<power>,<feed> ...`, up to 24 records per reply. Start at zero and advance by the actual number returned until total. Check ID and index every time. Draw powered segments on the 55 × 55 mm bed. |
| `LS1 START/PAUSE/RESUME/CANCEL <id>`, `LS1 CLEAR JOB <id>` | Substitute one verb. Use the ID from prepare/status and the state rules in the [native reference](native-jobs.md#monitor-and-operate-a-job). Network controls accept tf- IDs. Upload/prepare and execution are distinct user actions. |
| `LS1 HOME`, `LS1 FRAME`, `LS1 JOBFRAME <id>` | Require SCREENHOME, SCREENFRAME or JOBFRAME respectively. Home in idle, frame the bed in idle, or frame a matching ready job. Framing includes homing and can energize the beam. These requests may stay open during positioning; suspend polling on that link. Successful framing replies `LS1 OK FRAME`. |
| `LS1 SAMPLE <tf-id> <pattern> <peak> <feed>` | JOBTOOLS1. Prepare a line (1) or three patches (3), power 1–1000, feed in mm/min within the profile. Follow the normal preview and start sequence. |
| `LS1 TUNE <id> <feed_pct> <power_pct>` | JOBTOOLS1. Set each override to 50–120 during running or paused; verify accepted factors via live status. |
| `WEB DELETE <path_hex>` | With SCREENDELETE, delete a selected engraving file while idle after user confirmation. Refresh the directory after acknowledgement. |

**Example:** For a file named `tag.nc` in the root, send `WEB PREPARE 7461672e6e63`. Capture the returned job ID and block count; the device chooses the ID on each preparation. A read-only viewer can stop at preview.

### Transfer a file from the app to the T1 card

Require WEBUPLOAD1 and idle. POST to `/device/upload` with the same action header, a fresh **16-character lowercase hex** token in `X-Transfer`, and the operation in `X-Operation`. Keep that token for the whole transaction. Send one request at a time.

| X-Operation | X-Position | Raw body | Expected reply |
| --- | --- | --- | --- |
| UPLOAD | Total file size in bytes | UTF-8 basename | `OFFSET 0` for a new transfer, current offset for an identical retry |
| BLOCK | Zero-based byte offset | 1–4096 original file bytes | `OFFSET <next>` |
| OFFSET | Omit | Empty | `OFFSET <next>`, or `DONE <size>` for the last completed transfer |
| COMMIT | Omit | Empty | `DONE <size>` |
| ABORT | Omit | Empty | `OK` for an active transfer |

Use a nonempty file and a new root filename ending in .gcode, .gc or .nc (case-insensitive). Filename limit is 240 UTF-8 bytes; exclude leading dots, path separators, control characters and reserved filename punctuation. Existing files are refused. The controller publishes the destination name after commit. If a BLOCK reply is lost, query OFFSET with the same token; seek the source to the confirmed offset and continue with identical bytes. On a lost COMMIT reply retry COMMIT with the same token. Abort on source changes. The device expires an inactive transfer after five minutes when processing the next request, or invalidates it on media change; re-list before starting a new transaction. A completed transfer still needs separate preparation and explicit start.

## Dedicated screen socket

The companion service accepts one TCP client on the CustomX hotspot interface at **192.168.4.1:8080**. Send LF-terminated LS1 requests, one outstanding at a time. This is a restricted panel dispatcher. Use HTTP for home-LAN access or native USB for record upload. Screen capabilities include JOBTOOLS1, TFJOB, SCREENPREVIEW, SCREENHOME, SCREENFRAME, JOBFRAME and SCREENDELETE when available. Encode UTF-8 path bytes as hex. Use a fresh `tf-` prefixed ID for a screen-selected job.

1. For a fresh selection send `LS1 TF ROOT`. For a subpath append `LS1 TF PATH <hex>` in chunks of at most 85 bytes of path data, up to 1024 bytes total. Build the whole root-relative path before opening it.
2. Send `LS1 TF LIST`, then repeat `LS1 TF NEXT` until `LS1 TF END`. Entries are `LS1 TF ENTRY D|F <name_hex>`. To navigate, rebuild the path starting at ROOT. ROOT, PATH and LIST each acknowledge with `LS1 OK TF <verb>`.
3. Rebuild the selected file path, then `LS1 TF OPEN` → `LS1 OK TF OPEN <bytes>`. With TFJOB, `LS1 TF PREPARE <tf-id> [<anchor> <x_um> <y_um>]` → `LS1 OK TF PREPARE <id> <blocks>`. The native job is staged internally. Use PREVIEW, explicit START and live status as above.
4. To delete the opened regular file, require SCREENDELETE and request `LS1 TF DELETE`. On disconnect or tf-session/tf-changed/tf-io, discard the cursor and start at ROOT. Do not retry NEXT blindly after a lost reply.
5. The USB TF dispatcher additionally exposes `LS1 TF STATUS` (ABSENT/READY) and `LS1 TF READ` (up to 256 raw bytes as `LS1 TF DATA <hex>`, or END). The HTTP dispatcher uses WEB operations instead of a persistent TF selection. On USB, `LS1 IMPORTGCODE <id>` requires IMPORTGCODE and the fixed import path; the filename form requires TFIMPORT and selects a root file.
