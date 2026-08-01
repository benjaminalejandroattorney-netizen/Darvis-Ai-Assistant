import re
import subprocess
import webbrowser
from ctypes import POINTER, cast
from datetime import datetime

from comtypes import CLSCTX_ALL
from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume

from Engine import config

_pending_action: str | None = None


def _volume_interface():
    devices = AudioUtilities.GetSpeakers()
    interface = devices.Activate(IAudioEndpointVolume._iid_, CLSCTX_ALL, None)
    return cast(interface, POINTER(IAudioEndpointVolume))


def _adjust_volume(delta: float) -> str:
    volume = _volume_interface()
    current = volume.GetMasterVolumeLevelScalar()
    new_level = min(1.0, max(0.0, current + delta))
    volume.SetMasterVolumeLevelScalar(new_level, None)
    return f"Volume set to {round(new_level * 100)}%."


def _set_mute(muted: bool) -> str:
    _volume_interface().SetMute(1 if muted else 0, None)
    return "Muted." if muted else "Unmuted."


def _open_target(name: str) -> str:
    name = name.strip()
    for keyword, path in config.APP_PATHS.items():
        if keyword in name:
            try:
                subprocess.Popen(path)
                return f"Opening {keyword}."
            except OSError:
                return f"Couldn't find {keyword} on this machine."
    for keyword, url in config.SITE_URLS.items():
        if keyword in name:
            webbrowser.open(url)
            return f"Opening {keyword}."
    return f"I don't know how to open '{name}'."


def _execute_pending(action: str) -> str:
    if action == "shutdown":
        subprocess.Popen(["shutdown", "/s", "/t", "0"])
        return "Shutting down."
    if action == "restart":
        subprocess.Popen(["shutdown", "/r", "/t", "0"])
        return "Restarting."
    return "Cancelled."


def try_handle(text: str) -> str | None:
    global _pending_action
    normalized = text.strip().lower()

    if _pending_action:
        action, _pending_action = _pending_action, None
        if normalized in ("yes", "confirm", "yes confirm", "do it", "yes please"):
            return _execute_pending(action)
        return "Okay, cancelled."

    if re.search(r"\bshut ?down\b|\bturn off (the )?(computer|pc)\b", normalized):
        _pending_action = "shutdown"
        return "Are you sure you want to shut down? Say 'yes' to confirm."

    if re.search(r"\brestart\b", normalized):
        _pending_action = "restart"
        return "Are you sure you want to restart? Say 'yes' to confirm."

    match = re.match(r"open (.+)", normalized)
    if match:
        return _open_target(match.group(1))

    if "volume up" in normalized:
        return _adjust_volume(0.1)
    if "volume down" in normalized:
        return _adjust_volume(-0.1)
    if "unmute" in normalized:
        return _set_mute(False)
    if "mute" in normalized:
        return _set_mute(True)

    if "time" in normalized:
        return f"It's {datetime.now().strftime('%I:%M %p')}."
    if "date" in normalized:
        return f"Today is {datetime.now().strftime('%A, %B %d, %Y')}."

    return None
