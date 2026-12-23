"""ari-tools bluesky collection profile."""

import argparse
import os
from datetime import datetime
from pathlib import PurePosixPath

import numpy as np
from bluesky import plan_stubs as bps
from bluesky import plans as bp
from bluesky import preprocessors as bpp
from bluesky.callbacks.best_effort import BestEffortCallback
from bluesky.callbacks.buffer import BufferingWrapper
from bluesky.magics import BlueskyMagics
from bluesky.run_engine import RunEngine, autoawait_in_bluesky_event_loop
from bluesky.utils import ProgressBarManager, ts_msg_hook
from bluesky_tiled_plugins import TiledWriter
from IPython.core.getipython import get_ipython
from IPython.terminal.interactiveshell import TerminalInteractiveShell
from nslsii import configure_bluesky_json_logging, configure_bluesky_tracing
from nslsii.ophyd_async.devices import (
    BeckhoffGPIO,
    ContAcqQuadEM,
    NSLS2StorageRing,
    PPSShutter,
    Slits,
)
from nslsii.ophyd_async.providers import NSLS2PathProvider
from nslsii.suspenders import BeamCurrentSuspender
from nslsii.utils import (
    ProposalIDPrompt,
    open_redis_client,
    print_proposal_info,
    print_version_info,
)
from ophyd_async.core import init_devices
from ophyd_async.epics.adcore import ADWriterFactory, ContAcqDetector
from ophyd_async.epics.advimba import VimbaDriverIO
from ophyd_async.epics.motor import Motor
from redis_json_dict.redis_json_dict import RedisJSONDict
from tiled.client import from_uri, simple

import ari_tools
from ari_tools.devices.motors import (
    DiagnosticScreen,
    FivePointMirror,
    HorizontalExitSlit,
    M3Mirror,
    SineBarMirror,
    ThreePointMirror,
    VerticalExitSlit,
)
from ari_tools.devices.vacuum import GateValveStatus
from ari_tools.utils import ConnectionRecorder

# isort: split
# Queue Server discovers plans bound by name, not functions inside bp and bps.
from bluesky.plan_stubs import mv, mvr
from bluesky.plans import count, list_scan, rel_scan, scan

from ari_tools.plans import grid_scan
from ari_tools.plans.commissioning import (
    align,
    knife_edge_scan,
    mirror_pitch_scan,
    snapshot,
)

# Have ophyd-async keep detector state constant when not explicitly overridden
os.environ["OPHYD_ASYNC_PRESERVE_DETECTOR_STATE"] = "YES"

# Attempt to extract beamline acronym from environment variables.
TLA = os.environ.get("ENDSTATION_ACRONYM") or os.environ.get("BEAMLINE_ACRONYM")
if not TLA:
    raise RuntimeError(
        "TLA could not be determined from ENDSTATION_ACRONYM or"
        " BEAMLINE_ACRONYM environment variables.",
    )
else:
    TLA = TLA.upper()

# Mechanism for passing arguments to the profile.
_parser = argparse.ArgumentParser("Collection profile for ari-tools.")
_parser.add_argument(
    "--mock",
    action="store_true",
    help="Run the profile in mock mode with simulated devices and metadata.",
)
_parser.add_argument(
    "--local-tiled",
    action="store_true",
    help="Use a temporary local Tiled catalog while keeping devices and metadata live.",
)

_args, _ = _parser.parse_known_args()
_bs_mock = os.environ.get("BS_MOCK", "0")
if _bs_mock not in ("0", "1"):
    raise RuntimeError(f"BS_MOCK must be 0 or 1, not {_bs_mock!r}.")
MOCK = _args.mock or _bs_mock == "1"
LOCAL_TILED = MOCK or _args.local_tiled

# Where TiledWriter backs up documents it could not write to Tiled.
if LOCAL_TILED:
    TILED_BACKUP_ROOT = "/tmp/bluesky-docs"
else:
    TILED_BACKUP_ROOT = f"/nsls2/data/{TLA.lower()}/shared/config/bluesky/tiled_backup"

print_version_info(additional_packages=["ari_tools"])

# Construct a RunEngine with either an in-process metadata dict,
# or a redis-backed metadata store.
# The Redis host comes from $REDIS_HOST, or nslsii derives it from the hostname.
if not MOCK:
    RE = RunEngine(RedisJSONDict(open_redis_client(redis_ssl=True), ""))  # type: ignore
else:
    RE = RunEngine(
        {
            "data_session": "pass-123456",
            "cycle": (
                f"{datetime.today().year}-{(datetime.today().month - 1) // 4 + 1}"
            ),
            "proposal": {
                "title": "Mock proposal",
                "type": "commissioning",
                "pi_name": os.getenv("USER", "Unknown"),
            },
        }
    )

# Display active proposal information in the console.
print_proposal_info(RE.md)

# Add tools package version alongside bluesky/ophyd/ophyd-async etc.
RE.md["versions"]["ari_tools"] = ari_tools.__version__

# Beamline and facility metadata
RE.md["facility"] = "NSLS-II"
RE.md["beamline_id"] = "29-ID-2"
RE.md["group"] = "ARI"

# Get the IPython shell and set up the custom prompt to show the current proposal ID.
ipython = get_ipython()
if ipython is not None and isinstance(ipython, TerminalInteractiveShell):
    ipython.prompts = ProposalIDPrompt(RE, ipython)

    # Enable bluesky magics
    BlueskyMagics.RE = RE
    ipython.register_magics(BlueskyMagics)
    autoawait_in_bluesky_event_loop()

    # Enable interactive mode for matplotlib
    import matplotlib.pyplot as plt

    plt.ion()

    # Make tracebacks minimal by default to reduce clutter.
    # Use %tb verbose to view full traceback.
    ipython.run_line_magic("xmode", "minimal")

# Write log records of bluesky, ophyd, ophyd-async, nslsii, this package, and IPython,
# plus a summary of every document RE emits, as JSON lines for log collectors such as
# Grafana Alloy/Loki. Files go to $BLUESKY_JSON_LOG_DIR (default /var/log/bluesky).
if MOCK or not os.access(
    os.environ.get("BLUESKY_JSON_LOG_DIR", "/var/log/bluesky"), os.W_OK
):
    os.environ["BLUESKY_JSON_LOG_DIR"] = "/tmp/bluesky-logs"
    os.makedirs(os.environ["BLUESKY_JSON_LOG_DIR"], exist_ok=True)
configure_bluesky_json_logging(
    ipython=ipython,
    RE=RE,
    extra_loggers=["ari_tools"],
)

# In mock mode there is normally no tracing collector; explicit OTEL settings win.
if MOCK:
    os.environ.setdefault("OTEL_SDK_DISABLED", "true")
configure_bluesky_tracing()

# Set up the Tiled clients for data acquisition and reading based on the environment.
if not LOCAL_TILED:
    # Typically $TLA/raw. Replace with beamline-specific catalog.
    daq_tiled_catalog = f"{TLA.lower()}/raw"

    tiled_writing_client = from_uri(
        "https://tiled.nsls2.bnl.gov",
        api_key=os.environ.get(f"TILED_BLUESKY_WRITING_API_KEY_{TLA}", ""),
    )[daq_tiled_catalog]

    # Use acquisition qos to prioritize this client's requests for data acquisition
    tiled_writing_client.context.http_client.headers["tiled-qos"] = "acquisition"

    if ipython is not None and isinstance(ipython, TerminalInteractiveShell):
        tiled_reading_client = c = from_uri("https://tiled.nsls2.bnl.gov")[
            daq_tiled_catalog
        ]
else:
    # Live cameras still write assets under the proposals directory.
    tiled_writing_client = tiled_reading_client = c = simple(
        readable_storage=None if MOCK else f"/nsls2/data/{TLA.lower()}/proposals"
    )


# Subscribe the tiled writer to the RunEngine, buffered so slow writes don't block it
tiled_writer = TiledWriter(tiled_writing_client, backup_directory=TILED_BACKUP_ROOT)
RE.subscribe(BufferingWrapper(tiled_writer))

# Set up our default path provider
path_provider = NSLS2PathProvider(
    RE.md, base_data_dir=None if not MOCK else PurePosixPath("/tmp")
)

print("\nInitializing devices...\n")

# Record connection outcomes so an unavailable IOC does not block other devices.
connections = ConnectionRecorder()
with init_devices(mock=MOCK, timeout=10.0, on_connect_hook=connections):
    # Storage ring device that provides ops mode and beam current information
    storage_ring = NSLS2StorageRing()

    # PPS shutters for the ARI (29-ID-2) branch, served by the shared 29-ID EPS IOC
    fe_shutter = PPSShutter("XF:29IDA-PPS{Sh:FE}")
    l2_s2_shutter = PPSShutter("XF:29ID2-PPS{L2-S2}")
    l2_s6_shutter = PPSShutter("XF:29ID2-PPS:1{L2-S6}")
    l2_s4_shutter = PPSShutter("XF:29ID2-PPS:2{L2-S4}")

    # Four-blade slits on MDrive steppers
    m1_slits = Slits("XF:29ID2-OP{Slt:M1-Ax:")
    m2_slits = Slits("XF:29ID2-OP{Slt:M2-Ax:")
    m3_slits = Slits("XF:29ID2-OP:1{Slt:M3-Ax:")
    m4_slits_1 = Slits("XF:29ID2-OP:1{Slt:M4-Ax:")
    m4_slits_2 = Slits("XF:29ID2-OP:2{Slt:M4-Ax:")

    # Diagnostic screens on MDrive steppers
    diag_1 = DiagnosticScreen("XF:29ID2-OP{Diag:1")
    m1_diag = DiagnosticScreen("XF:29ID2-OP{Diag:M1")
    m2_diag = DiagnosticScreen("XF:29ID2-OP{Diag:M2")
    m3_diag = DiagnosticScreen("XF:29ID2-OP:1{Diag:M3")

    # Single MDrive axes
    m4_diag_1_yag = Motor("XF:29ID2-OP:1{Diag:M4-Ax:YaG}Mtr")
    m4_diag_2_yag = Motor("XF:29ID2-OP:2{Diag:M4-Ax:YaG}Mtr")
    exit_slit_diag_2_yag = Motor("XF:29ID2-OP:2{Diag:Slt-Ax:YaG}Mtr")
    abs_diag_2_e = Motor("XF:29ID2-OP:2{Diag:Abs-Ax:E}Mtr")
    pa_rz = Motor("XF:29ID2-OP:2{PA:1-Ax:Rz}Mtr")

    # ADVimba cameras
    cam_a_4 = ContAcqDetector[VimbaDriverIO](
        "XF:29ID2-BI{RG:A-Cam:4}",
        ADWriterFactory.hdf(path_provider),
        driver_cls=VimbaDriverIO,
    )
    cam_a_5 = ContAcqDetector[VimbaDriverIO](
        "XF:29ID2-BI{RG:A-Cam:5}",
        ADWriterFactory.hdf(path_provider),
        driver_cls=VimbaDriverIO,
    )
    cam_a_6 = ContAcqDetector[VimbaDriverIO](
        "XF:29ID2-BI{RG:A-Cam:6}",
        ADWriterFactory.hdf(path_provider),
        driver_cls=VimbaDriverIO,
    )

    # Mirrors and grating on the Power PMAC IOCs; fine pitch axes on the piezo IOCs
    m1 = FivePointMirror("XF:29ID2-OP{Mir:1")
    m2 = SineBarMirror("XF:29ID2-OP{Mir:2")
    grating = SineBarMirror("XF:29ID2-OP{Mir:Grt")

    # Exit slits and M3 on the Power PMAC IOCs; M3 fine pitch on a piezo IOC
    exit_slit_h = HorizontalExitSlit("XF:29ID2-OP{Slt:H")
    exit_slit_v = VerticalExitSlit("XF:29ID2-OP{Slt:V")
    m3 = M3Mirror("XF:29ID2-OP{Mir:3")

    # M4 of each branch on the Power PMAC IOCs; both piezo fine pitches use Rxf.
    m4_1 = ThreePointMirror("XF:29ID2-OP:1{Mir:4")
    m4_2 = ThreePointMirror("XF:29ID2-OP:2{Mir:4")

    # nsls2em-ioc publishes each CB1-gated all-channels block on NDArray address 14.
    # D-3 and D-4 configure the same RG:D-EM:3 prefix in ioc_host_vars; neither
    # physical instrument can be selected unambiguously until the IOCs are corrected.
    em_a_4 = ContAcqQuadEM("XF:29ID2-BI{RG:A-EM:4}", all_channels_address=14)
    em_a_5 = ContAcqQuadEM("XF:29ID2-BI{RG:A-EM:5}", all_channels_address=14)
    em_a_6 = ContAcqQuadEM("XF:29ID2-BI{RG:A-EM:6}", all_channels_address=14)
    em_b_5 = ContAcqQuadEM("XF:29ID2-BI{RG:B-EM:5}", all_channels_address=14)
    em_b_6 = ContAcqQuadEM("XF:29ID2-BI{RG:B-EM:6}", all_channels_address=14)
    em_b_7 = ContAcqQuadEM("XF:29ID2-BI{RG:B-EM:7}", all_channels_address=14)
    em_b_8 = ContAcqQuadEM("XF:29ID2-BI{RG:B-EM:8}", all_channels_address=14)
    em_d_1 = ContAcqQuadEM("XF:29ID2-BI{RG:D-EM:1}", all_channels_address=14)
    em_d_2 = ContAcqQuadEM("XF:29ID2-BI{RG:D-EM:2}", all_channels_address=14)

    # Terminal positions and models from the ARI gpio-a-2 and gpio-b-2 elio IOCs.
    gpio_a_2 = BeckhoffGPIO(
        "XF:29ID2-ES",
        "GPIO:1",
        {
            1: "EL3202",
            2: "EL3214",
            3: "EL3154",
            **dict.fromkeys(range(4, 10), "EL3318"),
            10: "EL1808",
            11: "EL2808",
        },
    )
    gpio_b_2 = BeckhoffGPIO(
        "XF:29ID2-ES",
        "GPIO:2",
        {**dict.fromkeys(range(1, 4), "EL3318"), 4: "EL1808", 5: "EL1808", 6: "EL2808"},
    )

    # ARI's fast shutter and filter wheel are upstream of the branch split.
    fast_shutter = Motor("XF:29ID2-OP{Sh:Fast-Ax:E}Mtr")
    filter_wheel = Motor("XF:29ID2-OP{Fltr:1-Ax:Rz}Mtr")

    # Read-only valve positions from the shared 29-ID EPS IOC, plc-va substitutions.
    gv_a_diag_1 = GateValveStatus("XF:29IDA-VA{Diag:1-GV:1}")
    gv_a_mir_1 = GateValveStatus("XF:29IDA-VA{Mir:1-GV:1}")
    gv_diag_m1 = GateValveStatus("XF:29ID2-VA{Diag:M1-GV:1}")
    gv_mir_2 = GateValveStatus("XF:29ID2-VA{Mir:2-GV:1}")
    gv_ps_1 = GateValveStatus("XF:29ID2-VA{PS:1-GV:1}")
    gv_slt_v = GateValveStatus("XF:29ID2-VA{Slt:V-GV:1}")
    gv_mir_3_1 = GateValveStatus("XF:29ID2-VA:1{Mir:3-GV:1}")
    gv_ps_2_1 = GateValveStatus("XF:29ID2-VA:1{PS:2-GV:1}")
    gv_mir_4_1 = GateValveStatus("XF:29ID2-VA:1{Mir:4-GV:1}")
    gv_diag_m4_1 = GateValveStatus("XF:29ID2-VA:1{Diag:M4-GV:1}")
    gv_mir_3_2 = GateValveStatus("XF:29ID2-VA:2{Mir:3-GV:1}")
    gv_ps_1_2 = GateValveStatus("XF:29ID2-VA:2{PS:1-GV:1}")
    gv_gc_1_2 = GateValveStatus("XF:29ID2-VA:2{GC:1-GV:1}")
    gv_diag_abs_2 = GateValveStatus("XF:29ID2-VA:2{Diag:Abs-GV:1}")
    gv_mir_4_2 = GateValveStatus("XF:29ID2-VA:2{Mir:4-GV:1}")
    gv_ps_2_2 = GateValveStatus("XF:29ID2-VA:2{PS:2-GV:1}")

# Subscribe the best effort callback
bec = BestEffortCallback()
RE.subscribe(bec)

# Disable bec printout of baseline readings
# since it is kind of noisy
bec.disable_baseline()

# Configure the default terminal progress bar manager
RE.waiting_hook = ProgressBarManager()  # type: ignore

# Optionally enable ts_msg_hook for debugging
# RE.msg_hook = ts_msg_hook

# The beam current suspender needs a connected storage ring to subscribe.
if "storage_ring" in connections.connected:
    RE.install_suspender(BeamCurrentSuspender(storage_ring, 100.0))
else:
    print("Beam current suspender not installed (storage_ring not connected)")

# Capture connected beamline state at the start and end of every run, without
# triggering acquiring detectors or including the fast shutter in the baseline.
baseline_devices = {
    "storage_ring": storage_ring,
    "fe_shutter": fe_shutter,
    "l2_s2_shutter": l2_s2_shutter,
    "l2_s6_shutter": l2_s6_shutter,
    "l2_s4_shutter": l2_s4_shutter,
    "m1_slits": m1_slits,
    "m2_slits": m2_slits,
    "m3_slits": m3_slits,
    "m4_slits_1": m4_slits_1,
    "m4_slits_2": m4_slits_2,
    "diag_1": diag_1,
    "m1_diag": m1_diag,
    "m2_diag": m2_diag,
    "m3_diag": m3_diag,
    "m4_diag_1_yag": m4_diag_1_yag,
    "m4_diag_2_yag": m4_diag_2_yag,
    "exit_slit_diag_2_yag": exit_slit_diag_2_yag,
    "abs_diag_2_e": abs_diag_2_e,
    "pa_rz": pa_rz,
    "m1": m1,
    "m2": m2,
    "grating": grating,
    "exit_slit_h": exit_slit_h,
    "exit_slit_v": exit_slit_v,
    "m3": m3,
    "m4_1": m4_1,
    "m4_2": m4_2,
    "gpio_a_2": gpio_a_2,
    "gpio_b_2": gpio_b_2,
    "filter_wheel": filter_wheel,
    "gv_a_diag_1": gv_a_diag_1,
    "gv_a_mir_1": gv_a_mir_1,
    "gv_diag_m1": gv_diag_m1,
    "gv_mir_2": gv_mir_2,
    "gv_ps_1": gv_ps_1,
    "gv_slt_v": gv_slt_v,
    "gv_mir_3_1": gv_mir_3_1,
    "gv_ps_2_1": gv_ps_2_1,
    "gv_mir_4_1": gv_mir_4_1,
    "gv_diag_m4_1": gv_diag_m4_1,
    "gv_mir_3_2": gv_mir_3_2,
    "gv_ps_1_2": gv_ps_1_2,
    "gv_gc_1_2": gv_gc_1_2,
    "gv_diag_abs_2": gv_diag_abs_2,
    "gv_mir_4_2": gv_mir_4_2,
    "gv_ps_2_2": gv_ps_2_2,
}
left_out = [name for name in baseline_devices if name not in connections.connected]
if left_out:
    print(f"Left out of the baseline (not connected): {', '.join(left_out)}")
sd = bpp.SupplementalData(
    baseline=[
        device
        for name, device in baseline_devices.items()
        if name in connections.connected
    ]
)
RE.preprocessors.append(sd)
