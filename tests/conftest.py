import atexit
import os
import shutil
import socket
import tempfile

# Importing the app loads config.yaml from its data folder, by default this machine's install (#585): every test gets a
# temporary one, and a test that needs its own sets UNSHACKLARR_DATA itself. A DOWNSTREAM_DATA exported in the shell
# would win over both and send the tests' writes to a real install.
os.environ.pop("DOWNSTREAM_DATA", None)
DATA = tempfile.TemporaryDirectory(prefix="downstream-tests-")
atexit.register(
    DATA.cleanup
)  # removed when the run ends, without the ResourceWarning of an implicit cleanup
os.environ["UNSHACKLARR_DATA"] = DATA.name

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

# No test may reach past this machine's test doubles. An installed unshackle would be started for real, and waited on
# for up to 90 s; every app a test starts would ask github.com for the latest release. CI has no unshackle at all.
_which, _getaddrinfo = shutil.which, socket.getaddrinfo


def _no_installed_unshackle(cmd, *args, **kwargs):
    return None if cmd == "unshackle" else _which(cmd, *args, **kwargs)


def _no_github(host, *args, **kwargs):
    if host == "github.com":
        raise socket.gaierror(socket.EAI_NONAME, "the tests are offline")
    return _getaddrinfo(host, *args, **kwargs)


shutil.which, socket.getaddrinfo = _no_installed_unshackle, _no_github
