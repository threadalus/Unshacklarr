import atexit
import os
import tempfile

import pytest

# Importing the app loads config.yaml from its data folder, by default this machine's install (#585): every test gets a
# temporary one, and a test that needs its own sets UNSHACKLARR_DATA itself. A DOWNSTREAM_DATA exported in the shell
# would win over both and send the tests' writes to a real install.
os.environ.pop("DOWNSTREAM_DATA", None)
DATA = tempfile.TemporaryDirectory(prefix="downstream-tests-")
atexit.register(
    DATA.cleanup
)  # removed when the run ends, without the ResourceWarning of an implicit cleanup
os.environ["UNSHACKLARR_DATA"] = DATA.name


@pytest.hookimpl(optionalhook=True)  # pytest-xdist may be missing from an older venv
def pytest_xdist_auto_num_workers(config):
    """Half the cores, 4 at most: more starves the browser tests of the time their waits allow. Test files named one
    by one stay in this process, where starting workers would cost more than it saves."""
    if all(".py" in arg for arg in config.args):
        return 0
    return max(1, min(4, (os.cpu_count() or 2) // 2))


# The settings the app reads from the environment (sync.SETTINGS_FROM_ENV, TZ aside): exported in the shell, they would
# send the tests to a real Sonarr or unshackle (#581). A test that needs one sets it itself.
for name in (
    "UNSHACKLE_URL",
    "UNSHACKLE_API_KEY",
    "DOWNLOADS",
    "UNSHACKLE_DOWNLOADS",
    "COOKIES_DIR",
    "CACHE_DIR",
    "UNSHACKLE_CONFIG_DIR",
    "UNSHACKLE_TEMP_DIR",
    "SONARR_URL",
    "SONARR_API_KEY",
    "SONARR_DOWNLOADS",
):
    os.environ.pop(name, None)
