# Motorized devices

`ari_tools.devices.motors` provides ophyd-async devices built on
`nslsii.ophyd_async.devices.MotorizedStage`. Every axis is a motor record with PV
`<system>{<component>-Ax:<axis>}Mtr`, for example `XF:29ID2-OP{Diag:M1-Ax:YaG}Mtr`.
Virtual (pseudo) axes are motor records computed by the controller. Encoder axes
(`*e`) are read-only motor records. They are declared like motors, as
`nslsii.ophyd_async.devices.Encoder` annotations, but are not stage axes: they are in
the stage's `encoders`, not its `axes`, so moving a stage never writes to them. An
`Encoder` reads like a motor without a setpoint: its readback (`.RBV`) is the reading,
and its units (`.EGU`), resolutions (`.MRES`, `.ERES`) and offset (`.OFF`) are
configuration.

Pass `mock=True` to `init_devices` to work without EPICS.

## Diagnostic screens

`DiagnosticScreen` is for screens with a YAG (`yag`, `YaG`) and a multilayer (`ml`,
`ML`) axis: Diag 1, M1, M2 and M3. Each axis is an MDrive stepper, for example
`XF:29ID2-OP{Diag:M1-Ax:YaG}Mtr`.

Single-axis devices (the M4 diagnostic YAGs of both branches, the exit slit diagnostic
YAG, the absorber diagnostic element and PA Rz) are plain
`ophyd_async.epics.motor.Motor` instances in the collection profile.

```python
import bluesky.plan_stubs as bps
from ophyd_async.core import init_devices

from ari_tools.devices.motors import DiagnosticScreen

with init_devices():
    m1_diag = DiagnosticScreen("XF:29ID2-OP{Diag:M1")

RE(bps.mv(m1_diag.yag, 10))
```

## Optics

| Class | Used for | Motor axes | Encoders |
|---|---|---|---|
| `FivePointMirror` | M1 | steppers `x1`, `x2`, `y1`, `y2`, `y3`; virtual `x`, `y`, `rx`, `ry`, `rz`; piezo `ry_fine` | none |
| `SineBarMirror` | M2, grating | `rx_sinebar`, `x`; piezo `rx_fine` | `rx_enc`, `x_enc` |
| `HorizontalExitSlit` | Horizontal exit slit | `x`, `gap`, `rz` | `x_enc`, `gap_enc`, `rz_enc` |
| `VerticalExitSlit` | Vertical exit slit | `gap`, `rz` | `gap_enc`, `rz_enc` |
| `M3Mirror` | M3 | `x`; piezo `ry_fine` | `x_enc`, `ry_enc`, `rz_enc` |
| `ThreePointMirror` | M4 (both branches) | steppers `y1`, `y2`, `y3`; virtual `y`, `rx`, `rz`; piezo `rx_fine` | none |

The virtual axes of a `FivePointMirror` or `ThreePointMirror` drive its steppers, so
move either the steppers or the virtual axes in one `set`, not both. The fine pitch
record of the branch 2 M4 is named `Ryf`, so the profile overrides its suffix with
`axis_suffixes={"rx_fine": "Ryf"}`.

The axes are served by the Power PMAC IOCs, except the piezo fine-pitch axes (`Ryf`,
`Rxf`), which are served by the piezo IOCs.

```python
import bluesky.plan_stubs as bps
from ophyd_async.core import init_devices

from ari_tools.devices.motors import SineBarMirror

with init_devices():
    grating = SineBarMirror("XF:29ID2-OP{Mir:Grt")

RE(bps.mv(grating.rx_fine, 0.001))
```
