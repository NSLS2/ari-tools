"""Ophyd-Async motorized devices for the ARI (29-ID-2) beamline.

Every axis is an EPICS motor record named ``<system>{<component>-Ax:<axis>}Mtr``, for
example ``XF:29ID2-OP{Diag:M1-Ax:YaG}Mtr``. Virtual (pseudo) axes are motor records
computed by the controller. Encoder axes (``*e``) are motor records too, but read-only:
they are declared like motors, as `Encoder` annotations, and are not stage axes, so
moving a stage never writes to them.
"""

from typing import Annotated

from nslsii.ophyd_async.devices import AxisSuffix, Encoder, MotorizedStage
from ophyd_async.epics.motor import Motor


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


class FivePointMirror(MotorizedStage):
    """Mirror on five steppers (``x1``, ``x2``, ``y1``, ``y2``, ``y3``).

    The virtual axes ``x``, ``y``, ``rx`` (yaw), ``ry`` (pitch) and ``rz`` (roll) drive
    the same five steppers, so move either the steppers or the virtual axes in one
    `set`, not both. ``ry_fine`` is the piezo fine pitch.
    """

    x1: Motor
    x2: Motor
    y1: Motor
    y2: Motor
    y3: Motor
    x: Motor
    y: Motor
    rx: Annotated[Motor, AxisSuffix("Rx")]
    ry: Annotated[Motor, AxisSuffix("Ry")]
    rz: Annotated[Motor, AxisSuffix("Rz")]
    ry_fine: Annotated[Motor, AxisSuffix("Ryf")]


class SineBarMirror(MotorizedStage):
    """Sine-bar pitch mirror or grating, with read-only pitch and X encoders."""

    rx_sinebar: Annotated[Motor, AxisSuffix("Rxsb")]
    rx_fine: Annotated[Motor, AxisSuffix("Rxf")]
    x: Motor
    rx_enc: Annotated[Encoder, AxisSuffix("Rxe")]
    x_enc: Annotated[Encoder, AxisSuffix("Xe")]


class HorizontalExitSlit(MotorizedStage):
    """Horizontal exit slit: position, gap and roll, each with a read-only encoder."""

    x: Annotated[Motor, AxisSuffix("HX")]
    gap: Annotated[Motor, AxisSuffix("HGap")]
    rz: Annotated[Motor, AxisSuffix("HRz")]
    x_enc: Annotated[Encoder, AxisSuffix("HXe")]
    gap_enc: Annotated[Encoder, AxisSuffix("HGape")]
    rz_enc: Annotated[Encoder, AxisSuffix("HRze")]


class VerticalExitSlit(MotorizedStage):
    """Vertical exit slit: gap and roll, each with a read-only encoder."""

    gap: Annotated[Motor, AxisSuffix("VGap")]
    rz: Annotated[Motor, AxisSuffix("VRz")]
    gap_enc: Annotated[Encoder, AxisSuffix("VGape")]
    rz_enc: Annotated[Encoder, AxisSuffix("VRze")]


class M3Mirror(MotorizedStage):
    """M3: X stepper and piezo fine pitch, with read-only X, pitch and roll encoders."""

    x: Motor
    ry_fine: Annotated[Motor, AxisSuffix("Ryf")]
    x_enc: Annotated[Encoder, AxisSuffix("Xe")]
    ry_enc: Annotated[Encoder, AxisSuffix("Rye")]
    rz_enc: Annotated[Encoder, AxisSuffix("Rze")]


class ThreePointMirror(MotorizedStage):
    """Mirror on three vertical steppers (``y1``, ``y2``, ``y3``).

    The virtual axes ``y``, ``rx`` (pitch) and ``rz`` (roll) drive the same steppers, so
    move either the steppers or the virtual axes in one `set`, not both. ``rx_fine`` is
    the piezo fine pitch.
    """

    y1: Motor
    y2: Motor
    y3: Motor
    y: Motor
    rx: Annotated[Motor, AxisSuffix("Rx")]
    rz: Annotated[Motor, AxisSuffix("Rz")]
    rx_fine: Annotated[Motor, AxisSuffix("Rxf")]
