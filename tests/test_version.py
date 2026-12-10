from importlib.metadata import version

import ari_tools
from ari_tools._version import __version__


def test_package_imports():
    assert ari_tools.__name__ == "ari_tools"


def test_version_matches_installed_metadata():
    assert __version__ == version("ari-tools")
