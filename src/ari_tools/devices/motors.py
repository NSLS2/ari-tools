"""Ophyd-Async devices for the 29-ID diagnostic screens.

The screens are inserted by MDrive stepper axes defined in the mdrive IOCs of
``NSLS2/ioc_host_vars``. Axis PVs follow ``<prefix>-Ax:<axis>}Mtr``, e.g.
``XF:29ID2-OP{Diag:M1-Ax:YaG}Mtr``.
"""

from typing import Annotated

from nslsii.ophyd_async.devices import AxisSuffix, MotorizedStage
from ophyd_async.epics.motor import Motor

# TODO: The DiagnosticScreen and M3Diagnostic classes are copies of those from
# sxn_tools.devices.motors. Pick one of ari-tools or sxn-tools to hold these
# devices and import them in the other.


class DiagnosticScreen(MotorizedStage):
    """Diagnostic with a YAG screen and a multilayer (ML) axis."""

    yag: Annotated[Motor, AxisSuffix("YaG")]
    ml: Motor


class M3Diagnostic(DiagnosticScreen):
    """M3 diagnostic screens plus the branch's absorber diagnostic element.

    The absorber axis lives under ``{Diag:Abs`` rather than ``{Diag:M3``, so axis
    suffixes include the component, e.g. ``XF:29ID1-OP:1{Diag:Abs-Ax:E}Mtr``.

    Parameters
    ----------
    prefix
        Branch system prefix, e.g. ``XF:29ID1-OP:1{Diag:``.
    """

    yag: Annotated[Motor, AxisSuffix("M3-Ax:YaG")]
    ml: Annotated[Motor, AxisSuffix("M3-Ax:ML")]
    absorber: Annotated[Motor, AxisSuffix("Abs-Ax:E")]

    def __init__(self, prefix: str, name: str = ""):
        super().__init__(prefix, name=name, append_ax=False)
