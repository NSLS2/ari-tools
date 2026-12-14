# Motorized devices

`ari_tools.devices.motors` provides ophyd-async devices built on
`nslsii.ophyd_async.devices.MotorizedStage`. Every axis is a motor record with PV
`<system>{<component>-Ax:<axis>}Mtr`, for example `XF:29ID2-OP{Diag:M1-Ax:YaG}Mtr`.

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
