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
| Mirrors and grating | `m1`, `m2`, `grating`, `m3`, `m4_1`, `m4_2` |
| Four-blade slits | `m1_slits`, `m2_slits`, `m3_slits`, `m4_slits_1`, `m4_slits_2` |
| Horizontal and vertical exit slits | `exit_slit_h`, `exit_slit_v` |
| Filter wheel | `filter_wheel` |

### Diagnostics and detectors

| Device | Python name |
| --- | --- |
| Diagnostic screens | `diag_1`, `m1_diag`, `m2_diag`, `m3_diag` |
| M4 YAG screens | `m4_diag_1_yag`, `m4_diag_2_yag` |
| Branch 2 exit slit YAG and absorber | `exit_slit_diag_2_yag`, `abs_diag_2_e` |
| PA rotation (Rz) | `pa_rz` |
| Rack A cameras | `cam_a_4`, `cam_a_5`, `cam_a_6` |
| Rack A electrometers | `em_a_4`, `em_a_5`, `em_a_6` |
| Rack B electrometers | `em_b_5`, `em_b_6`, `em_b_7`, `em_b_8` |
| Rack D electrometers | `em_d_1`, `em_d_2` |

### Storage ring, shutters and I/O

| Device | Python name |
| --- | --- |
| Storage ring | `storage_ring` |
| Front-end and branch PPS shutters | `fe_shutter`, `l2_s2_shutter`, `l2_s6_shutter`, `l2_s4_shutter` |
| Fast shutter | `fast_shutter` |
| GPIO couplers | `gpio_a_2`, `gpio_b_2` |

### Gate valves (read-only status)

| Device | Python name |
| --- | --- |
| Shared front end | `gv_a_diag_1`, `gv_a_mir_1` |
| Common ARI optics | `gv_diag_m1`, `gv_mir_2`, `gv_ps_1`, `gv_slt_v` |
| Branch 1 | `gv_mir_3_1`, `gv_ps_2_1`, `gv_mir_4_1`, `gv_diag_m4_1` |
| Branch 2 | `gv_mir_3_2`, `gv_ps_1_2`, `gv_gc_1_2`, `gv_diag_abs_2`, `gv_mir_4_2`, `gv_ps_2_2` |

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
