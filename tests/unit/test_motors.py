import pytest
from nslsii.ophyd_async.devices import Encoder
from ophyd_async.core import init_devices

from ari_tools.devices.motors import (
    FivePointMirror,
    HorizontalExitSlit,
    M3Mirror,
    SineBarMirror,
    ThreePointMirror,
    VerticalExitSlit,
)


def _record(source: str) -> str:
    """Record name of a signal source such as ``mock+ca://<record>.RBV``."""
    return source.split("://", 1)[1].removesuffix(".RBV")


@pytest.mark.parametrize(
    ("device_cls", "prefix", "motor_axes", "encoder_axes"),
    [
        (
            FivePointMirror,
            "XF:29ID2-OP{Mir:1",
            ["X1", "X2", "Y1", "Y2", "Y3", "X", "Y", "Rx", "Ry", "Rz", "Ryf"],
            [],
        ),
        (SineBarMirror, "XF:29ID2-OP{Mir:2", ["Rxsb", "Rxf", "X"], ["Rxe", "Xe"]),
        (
            HorizontalExitSlit,
            "XF:29ID2-OP{Slt:H",
            ["HX", "HGap", "HRz"],
            ["HXe", "HGape", "HRze"],
        ),
        (VerticalExitSlit, "XF:29ID2-OP{Slt:V", ["VGap", "VRz"], ["VGape", "VRze"]),
        (M3Mirror, "XF:29ID2-OP{Mir:3", ["X", "Ryf"], ["Xe", "Rye", "Rze"]),
        (
            ThreePointMirror,
            "XF:29ID2-OP:1{Mir:4",
            ["Y1", "Y2", "Y3", "Y", "Rx", "Rz", "Rxf"],
            [],
        ),
    ],
)
async def test_motor_and_encoder_records(device_cls, prefix, motor_axes, encoder_axes):
    async with init_devices(mock=True):
        device = device_cls(prefix)

    motors = {_record(m.user_readback.source) for m in device.axes.values()}
    encoders = {
        _record(child.user_readback.source)
        for _, child in device.children()
        if isinstance(child, Encoder)
    }
    assert motors == {f"{prefix}-Ax:{axis}}}Mtr" for axis in motor_axes}
    assert encoders == {f"{prefix}-Ax:{axis}}}Mtr" for axis in encoder_axes}
