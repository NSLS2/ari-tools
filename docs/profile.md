# Collection profile

Start a session with `BS_PROFILE=collection pixi run start`. Use `RE` to run
plans, `connections.connected` to see which devices connected, and `c[uid]` to
read a run.

## Startup modes

The default uses live hardware and writes to `ari/raw`. `--mock`
simulates hardware; `--local-tiled` changes only the catalog and **keeps hardware live**.
Both live modes require the approved ARI `REDIS_HOST`. See [Start a session](how-to.md).
If `storage_ring` does not connect, the 100 mA beam-current suspender is not installed.

## Devices

Use the Python names directly at the collection prompt.

### Optics and slits

| Device | Python name |
| --- | --- |
| M1 five-point mirror | `m1` |
| M2 sine-bar mirror | `m2` |
| Grating with sine-bar pitch control | `grating` |
| M3 mirror with piezo fine pitch | `m3` |
| Branch 1 M4 three-point mirror | `m4_1` |
| Branch 2 M4 three-point mirror | `m4_2` |
| M1 four-blade slits | `m1_slits` |
| M2 four-blade slits | `m2_slits` |
| Branch 1 M3 four-blade slits | `m3_slits` |
| Branch 1 M4 four-blade slits | `m4_slits_1` |
| Branch 2 M4 four-blade slits | `m4_slits_2` |
| Horizontal exit slit | `exit_slit_h` |
| Vertical exit slit | `exit_slit_v` |
| Filter wheel upstream of the branch split | `filter_wheel` |

### Diagnostics and detectors

| Device | Python name |
| --- | --- |
| Diagnostic station 1 screens | `diag_1` |
| M1 diagnostic screens | `m1_diag` |
| M2 diagnostic screens | `m2_diag` |
| Branch 1 M3 diagnostic screens | `m3_diag` |
| Branch 1 M4 YAG screen axis | `m4_diag_1_yag` |
| Branch 2 M4 YAG screen axis | `m4_diag_2_yag` |
| Branch 2 exit slit YAG screen axis | `exit_slit_diag_2_yag` |
| Branch 2 absorber diagnostic element axis | `abs_diag_2_e` |
| Branch 2 PA rotation about Z | `pa_rz` |
| Rack A Vimba camera 4 | `cam_a_4` |
| Rack A Vimba camera 5 | `cam_a_5` |
| Rack A Vimba camera 6 | `cam_a_6` |
| Rack A electrometer 4 | `em_a_4` |
| Rack A electrometer 5 | `em_a_5` |
| Rack A electrometer 6 | `em_a_6` |
| Rack B electrometer 5 | `em_b_5` |
| Rack B electrometer 6 | `em_b_6` |
| Rack B electrometer 7 | `em_b_7` |
| Rack B electrometer 8 | `em_b_8` |
| Rack D electrometer 1 | `em_d_1` |
| Rack D electrometer 2 | `em_d_2` |

### Storage ring, shutters and I/O

| Device | Python name |
| --- | --- |
| Storage ring beam current and operating mode | `storage_ring` |
| Shared 29-ID front-end PPS shutter | `fe_shutter` |
| ARI L2-S2 PPS shutter | `l2_s2_shutter` |
| Branch 1 L2-S6 PPS shutter | `l2_s6_shutter` |
| Branch 2 L2-S4 PPS shutter | `l2_s4_shutter` |
| Fast shutter upstream of the branch split | `fast_shutter` |
| Rack A Beckhoff I/O coupler A2 (GPIO:1) | `gpio_a_2` |
| Rack B Beckhoff I/O coupler B2 (GPIO:2) | `gpio_b_2` |

### Gate valves (read-only status)

| Device | Python name |
| --- | --- |
| Shared diagnostic station 1 gate valve | `gv_a_diag_1` |
| Shared M1 mirror gate valve | `gv_a_mir_1` |
| ARI M1 diagnostic gate valve | `gv_diag_m1` |
| ARI M2 mirror gate valve | `gv_mir_2` |
| ARI PS1 gate valve | `gv_ps_1` |
| Vertical exit slit gate valve | `gv_slt_v` |
| Branch 1 M3 mirror gate valve | `gv_mir_3_1` |
| Branch 1 PS2 gate valve | `gv_ps_2_1` |
| Branch 1 M4 mirror gate valve | `gv_mir_4_1` |
| Branch 1 M4 diagnostic gate valve | `gv_diag_m4_1` |
| Branch 2 M3 mirror gate valve | `gv_mir_3_2` |
| Branch 2 PS1 gate valve | `gv_ps_1_2` |
| Branch 2 GC1 gate valve | `gv_gc_1_2` |
| Branch 2 absorber diagnostic gate valve | `gv_diag_abs_2` |
| Branch 2 M4 mirror gate valve | `gv_mir_4_2` |
| Branch 2 PS2 gate valve | `gv_ps_2_2` |

PPS shutters and `fast_shutter` are excluded from the queue. D-3 and D-4 electrometers are omitted because both IOC configurations claim `XF:29ID2-BI{RG:D-EM:3}`.

## Acceptance checks

On the ARI workstation, set `BEAMLINE_ACRONYM=ARI` (or `ENDSTATION_ACRONYM=ARI`)
and use your normal Tiled reader credentials.

- `pixi run acceptance`: read one scalar sample from the newest eligible successful
  run in `ari/raw`. No IOC access. Add `-s` to print the UID and field.
- `pixi run acceptance --hardware`: also acquire one dark frame from `cam_a_4`
  and read it back. Use only with the commissioning proposal active, the front-end
  shutter already closed, and exclusive use of the camera. This writes a run and a file.

Add `--collect-only` to preview either command without contacting the beamline.
