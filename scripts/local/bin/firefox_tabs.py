"""Lists and activates Firefox tabs through the local BroTab mediator."""

import concurrent.futures
import dataclasses
import http.client
import pathlib
import re
import socket
import subprocess
import time
from collections.abc import Sequence
from typing import Final

# BroTab 1.4.2: brotab/mediator/const.py, DEFAULT_MIN/MAX_HTTP_PORT.
_PORTS: Final[range] = range(4625, 4635)
_TIMEOUT: Final[float] = 2.0


class BrowserError(Exception):
    """Reports an unavailable browser or a stale tab selection."""


@dataclasses.dataclass(frozen=True)
class Tab:
    port: int
    mediator_pid: int
    window_id: int
    tab_id: int
    title: str
    url: str


@dataclasses.dataclass(frozen=True)
class TabSnapshot:
    tabs: Sequence[Tab] = ()
    errors: Sequence[str] = ()


def _request(port: int, path: str) -> str:
    connection = http.client.HTTPConnection("127.0.0.1", port, timeout=_TIMEOUT)
    try:
        connection.request("GET", path)
        response = connection.getresponse()
        body = response.read().decode("utf-8")
        if response.status != 200 or body.strip() == "<ERROR>":
            raise BrowserError("Firefox could not complete the request. Reopen the search.")
        return body
    finally:
        connection.close()


def _list_port(port: int) -> Sequence[Tab]:
    # Probe separately: a closed port is normal; a connected but broken bridge isn't.
    try:
        with socket.create_connection(("127.0.0.1", port), timeout=0.1):
            pass
    except ConnectionRefusedError:
        return ()
    pid = int(_request(port, "/get_pid"))
    if _request(port, "/get_browser").strip().lower() != "firefox":
        return ()
    tabs = []
    for line in _request(port, "/list_tabs").splitlines():
        identifier, title, url = line.split("\t", 2)
        window_id, tab_id = map(int, identifier.split("."))
        tabs.append(Tab(port, pid, window_id, tab_id, title, url))
    return tuple(tabs)


def list_tabs(ports: Sequence[int] = _PORTS) -> TabSnapshot:
    """Returns tabs from all connected Firefox profiles, plus bridge errors."""
    tabs: list[Tab] = []
    errors: list[str] = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=10) as executor:
        futures = {executor.submit(_list_port, port): port for port in ports}
        for future, port in futures.items():
            try:
                tabs.extend(future.result())
            except (OSError, http.client.HTTPException, ValueError, BrowserError) as exc:
                errors.append(f"Firefox bridge on port {port}: {exc}")
    return TabSnapshot(tuple(tabs), tuple(errors))


def activate(tab: Tab) -> None:
    """Selects an existing tab and focuses its window, rejecting stale bridges."""
    try:
        if int(_request(tab.port, "/get_pid")) != tab.mediator_pid:
            raise BrowserError("Firefox restarted. Reopen the search to refresh its tabs.")
        current = _list_port(tab.port)
        if not any(item.tab_id == tab.tab_id for item in current):
            raise BrowserError("This Firefox tab has closed. Reopen the search.")
        if _request(tab.port, f"/activate_tab/{tab.tab_id}?focused=1").strip() != "OK":
            raise BrowserError("Firefox did not confirm the tab switch. Reopen the search.")
    except (OSError, http.client.HTTPException, ValueError) as exc:
        raise BrowserError(f"Firefox is unavailable: {exc}") from exc


def focus_window(tab: Tab) -> None:
    """Activates the selected tab's X11 window, including its workspace."""
    try:
        status = pathlib.Path(f"/proc/{tab.mediator_pid}/status").read_text()
        browser_pid = next(line.split()[1] for line in status.splitlines()
                           if line.startswith("PPid:"))
        deadline = time.monotonic() + 3
        while time.monotonic() < deadline:
            # Activation in the extension is asynchronous. Wait for its active
            # tab and the corresponding native window title to catch up.
            active = _request(tab.port, "/get_active_tabs").split(",")
            if f"{tab.window_id}.{tab.tab_id}" in active:
                current = next((item for item in _list_port(tab.port)
                                if item.tab_id == tab.tab_id), None)
                if current is None:
                    raise BrowserError("This Firefox tab has closed. Reopen the search.")
                found = subprocess.run(
                    ["xdotool", "search", "--all", "--pid", browser_pid,
                     "--name", "^" + re.escape(current.title) + "( — | - |$)"],
                    capture_output=True, text=True, check=False, timeout=2,
                )
                windows = found.stdout.split()
                if len(windows) == 1:
                    subprocess.run(["xdotool", "windowactivate", "--sync", windows[0]],
                                   check=True, capture_output=True, timeout=3)
                    return
            time.sleep(0.05)
    except (OSError, ValueError, subprocess.SubprocessError, http.client.HTTPException) as exc:
        raise BrowserError(f"Could not bring Firefox forward: {exc}") from exc
    raise BrowserError("Could not identify a unique Firefox window for this tab.")
