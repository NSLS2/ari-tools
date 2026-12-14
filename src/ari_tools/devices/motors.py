"""Ophyd-Async devices for the 29-ID diagnostic screens.

The screens are inserted by MDrive stepper axes defined in the mdrive IOCs of
``NSLS2/ioc_host_vars``. Axis PVs follow ``<prefix>-Ax:<axis>}Mtr``, e.g.
``XF:29ID2-OP{Diag:M1-Ax:YaG}Mtr``.
"""

from typing import Annotated

from nslsii.ophyd_async.devices import AxisSuffix, MotorizedStage
from ophyd_async.epics.motor import Motor


class DiagnosticScreen(MotorizedStage):
    """Diagnostic with a YAG screen and a multilayer (ML) axis."""

    yag: Annotated[Motor, AxisSuffix("YaG")]
    ml: Motor
