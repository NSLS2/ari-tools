import pytest
from bluesky import RunEngine
from bluesky.run_engine import get_bluesky_event_loop, set_bluesky_event_loop
from nslsii.ophyd_async.devices import Encoder
from ophyd_async.core import init_devices, set_mock_value


@pytest.fixture
def RE():
    previous_loop = get_bluesky_event_loop()
    engine = RunEngine({}, call_returns_result=True)
    try:
        yield engine
    finally:
        if engine.state not in ("idle", "panicked"):
            engine.halt()
        engine.loop.call_soon_threadsafe(engine.loop.stop)
        engine._th.join()
        engine.loop.close()
        set_bluesky_event_loop(previous_loop)


@pytest.fixture
def encoder_acquisition(RE):
    with init_devices(mock=True):
        encoder = Encoder("TEST:ENC", name="encoder")
    set_mock_value(encoder.user_readback, 2.75)
    set_mock_value(encoder.motor_egu, "mm")
    return RE, encoder
