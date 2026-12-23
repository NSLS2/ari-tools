# ARI devices

Use `connections.connected` for the device names available in this session. The [collection profile](https://github.com/NSLS2/ari-tools/blob/main/src/ari_tools/profiles/collection.py) defines the PV mappings.

- **Optics:** `m1`, `m2`, `grating`, `m3`, `m4_1`, `m4_2`. ARI has separate horizontal and vertical exit slits: `exit_slit_h` and `exit_slit_v`.
- **Cameras:** `cam_a_4`, `cam_a_5`, `cam_a_6`.
- **Electrometers:** `em_a_4`–`em_a_6`, `em_b_5`–`em_b_8`, `em_d_1`, `em_d_2`. D-3 and D-4 are omitted: both IOC configurations claim `XF:29ID2-BI{RG:D-EM:3}`.
- **Shutters and valves:** PPS shutters and `fast_shutter` are excluded from the queue. Gate valves expose status only.
