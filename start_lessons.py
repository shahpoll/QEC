"""Start the local marimo guide. Press Control+C to stop the servers started here."""

import argparse
import errno
from html import unescape
from http.client import HTTPConnection, HTTPException
import os
from pathlib import Path
import re
import signal
import socket
import subprocess
import sys
import time


ROOT = Path(__file__).resolve().parent
HOST = "127.0.0.1"
FIRST_PORT = 2717  # Lesson 0. The original Lesson 1 address is still 2718.


def require_free_port(port):
    """Probe a loopback listener without making requests to another server."""
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as probe:
            # Allow an immediate restart after a clean shutdown (TIME_WAIT).
            probe.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            probe.bind((HOST, port))
            probe.listen(1)
    except OSError as exc:
        if exc.errno == errno.EADDRINUSE:
            raise SystemExit(
                f"Port {port} is already in use. No notebooks were started. "
                "If the guide is already running, use its pages or press Control+C "
                "in the original terminal before restarting."
            ) from None
        raise SystemExit(f"Cannot listen on {HOST}:{port}. {exc}") from None


def is_serving(notebook, port):
    """Check a newly launched notebook. A display filename cannot identify an old server."""
    connection = HTTPConnection(HOST, port, timeout=2)
    try:
        connection.request("GET", "/")
        response = connection.getresponse()
        page = response.read(131072)
    except ConnectionRefusedError:
        return False
    except (OSError, HTTPException) as exc:
        raise SystemExit(f"Could not read {notebook.name} on port {port}. {exc}") from None
    finally:
        connection.close()
    filename = re.search(rb"<marimo-filename\b[^>]*>([^<]+)</marimo-filename>", page)
    if response.status == 200 and filename:
        # marimo 0.25.2 can render a workspace-relative or absolute name.
        shown = Path(unescape(filename[1].decode(errors="replace").strip()))
        if shown in (notebook, notebook.relative_to(ROOT), Path(notebook.name)):
            return True
    raise SystemExit(f"Unexpected page on port {port}. Expected {notebook.name}.")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--investigations", action="store_true",
                        help="Open the five investigations on ports 2729 to 2733")
    labs = parser.parse_args(argv).investigations
    pattern = "lab_[0-9][0-9]_*.py" if labs else "[0-9][0-9]_*.py"
    notebooks = sorted((ROOT / "notebooks").glob(pattern))
    first = 2729 if labs else FIRST_PORT
    group = "investigations" if labs else "lessons"
    numbers = [int(n.name[4:6]) if labs else int(n.name[:2]) for n in notebooks]
    if numbers != list(range(1, 6) if labs else range(12)):
        raise SystemExit(f"Missing or duplicate {group}. Check the numbered files in notebooks/.")
    # Check the whole group before starting any child, including single-page sessions.
    for port in range(first, first + len(notebooks)):
        require_free_port(port)
    servers = []
    try:
        for port, notebook in enumerate(notebooks, start=first):
            process = subprocess.Popen(
                [sys.executable, "-m", "marimo", "run", notebook, "--headless",
                 "--host", HOST, "--port", str(port)],
                cwd=ROOT, stdout=subprocess.DEVNULL, start_new_session=True,
                # Parallel launches can race when rotating a shared daily log.
                env={**os.environ, "XDG_CACHE_HOME": str(ROOT / ".marimo-cache" / str(port))},
            )
            servers.append((notebook, port, process))

        deadline = time.monotonic() + 45
        for notebook, port, process in servers:
            while True:
                if process.poll() is not None or time.monotonic() >= deadline:
                    raise SystemExit(f"Could not start {notebook.name} on port {port}. See the terminal output above.")
                if is_serving(notebook, port):
                    break
                time.sleep(0.2)

        ready = False
        while True:
            for notebook, port, process in servers:
                if process.poll() is not None:
                    raise SystemExit(f"{notebook.name} stopped on port {port}. Check the terminal output.")
            if not ready:
                print(f"All {len(notebooks)} {group} are open. Start at http://{HOST}:{first}/", flush=True)
                print(f"Keep this terminal open. Press Control+C to stop the {group} started here.", flush=True)
                ready = True
            time.sleep(1)
    except KeyboardInterrupt:
        print(f"\nStopping the {group} started here.")
    finally:
        for _, _, process in servers:
            if process.poll() is None:
                process.terminate()
        # Bound shutdown even if a notebook is stuck closing a connection.
        deadline = time.monotonic() + 5
        for _, _, process in servers:
            try:
                process.wait(timeout=max(0, deadline - time.monotonic()))
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait()


if __name__ == "__main__":
    # Also clean up when the terminal closes or the launcher is stopped.
    signal.signal(signal.SIGHUP, signal.default_int_handler)
    signal.signal(signal.SIGTERM, signal.default_int_handler)
    main()
