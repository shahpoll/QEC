"""Start the local marimo guide. Press Control+C to stop the servers started here."""

import argparse
from http.client import HTTPConnection
import os
from pathlib import Path
import re
import signal
import subprocess
import time


ROOT = Path(__file__).resolve().parent
HOST = "127.0.0.1"
FIRST_PORT = 2717  # Lesson 0. The original Lesson 1 address is still 2718.


def is_serving(notebook, port):
    """Reuse the expected notebook and report an occupied port without changing it."""
    connection = HTTPConnection(HOST, port, timeout=2)
    try:
        connection.request("GET", "/")
        response = connection.getresponse()
        page = response.read(131072)
    except ConnectionRefusedError:
        return False
    except TimeoutError:
        raise SystemExit(f"Port {port} is occupied but did not respond. Check its server.") from None
    finally:
        connection.close()
    filename = re.search(rb"<marimo-filename\b[^>]*>([^<]+)</marimo-filename>", page)
    if response.status == 200 and filename and Path(filename[1].decode().strip()).name == notebook.name:
        return True
    raise SystemExit(f"Port {port} is in use by another page. Close it or free that port, then rerun.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--investigations", action="store_true",
                        help="Open the five investigations on ports 2729–2733")
    labs = parser.parse_args().investigations
    pattern = "lab_[0-9][0-9]_*.py" if labs else "[0-9][0-9]_*.py"
    notebooks = sorted((ROOT / "notebooks").glob(pattern))
    first = 2729 if labs else FIRST_PORT
    group = "investigations" if labs else "lessons"
    if not notebooks:
        raise SystemExit(f"No {group} found")
    servers = []
    try:
        for notebook in notebooks:
            port = first + (int(notebook.name[4:6]) - 1 if labs else int(notebook.name[:2]))
            if is_serving(notebook, port):
                continue
            process = subprocess.Popen(
                [ROOT / ".venv/bin/marimo", "run", notebook, "--headless",
                 "--host", HOST, "--port", str(port)],
                cwd=ROOT, stdout=subprocess.DEVNULL, start_new_session=True,
                # Parallel launches can race when rotating a shared daily log.
                env={**os.environ, "XDG_CACHE_HOME": str(ROOT / ".marimo-cache" / str(port))},
            )
            servers.append((notebook, port, process))

        deadline = time.monotonic() + 45
        for notebook, port, process in servers:
            while not is_serving(notebook, port):
                if process.poll() is not None or time.monotonic() >= deadline:
                    raise SystemExit(f"Could not start {notebook.name} on port {port}. See the terminal output above.")
                time.sleep(0.2)

        print(f"All {len(notebooks)} {group} are open. Start at http://{HOST}:{first}/", flush=True)
        if servers:
            print(f"Keep this terminal open. Press Control+C to stop the {group} started here.", flush=True)
            while all(process.poll() is None for _, _, process in servers):
                time.sleep(1)
            raise SystemExit("A lesson server stopped. Run this command again to reopen the guide.")
    except KeyboardInterrupt:
        print("\nStopping the lesson servers started here.")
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
