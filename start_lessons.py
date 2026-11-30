"""Start the local marimo guide. Press Control+C to stop the servers started here."""

from http.client import HTTPConnection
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
    finally:
        connection.close()
    filename = re.search(rb"<marimo-filename\b[^>]*>([^<]+)</marimo-filename>", page)
    if response.status == 200 and filename and Path(filename[1].decode().strip()).name == notebook.name:
        return True
    raise SystemExit(f"Port {port} is in use by another page. Close it or free that port, then rerun.")


def main():
    notebooks = sorted((ROOT / "notebooks").glob("[0-9][0-9]_*.py"))
    servers = []
    try:
        for notebook in notebooks:
            port = FIRST_PORT + int(notebook.name[:2])
            if is_serving(notebook, port):
                continue
            process = subprocess.Popen(
                [ROOT / ".venv/bin/marimo", "run", notebook, "--headless",
                 "--host", HOST, "--port", str(port)],
                cwd=ROOT, stdout=subprocess.DEVNULL,
            )
            servers.append((notebook, port, process))

        deadline = time.monotonic() + 45
        for notebook, port, process in servers:
            while not is_serving(notebook, port):
                if process.poll() is not None or time.monotonic() >= deadline:
                    raise SystemExit(f"Could not start {notebook.name} on port {port}. See the terminal output above.")
                time.sleep(0.2)

        print(f"All {len(notebooks)} lessons are open at their usual addresses. Start at http://{HOST}:{FIRST_PORT}/", flush=True)
        if servers:
            print("Keep this terminal open. Press Control+C to stop the lessons started here.", flush=True)
            while all(process.poll() is None for _, _, process in servers):
                time.sleep(1)
            raise SystemExit("A lesson server stopped. Run this command again to reopen the guide.")
    except KeyboardInterrupt:
        print("\nStopping the lesson servers started here.")
    finally:
        for _, _, process in servers:
            if process.poll() is None:
                process.terminate()
        for _, _, process in servers:
            process.wait()


if __name__ == "__main__":
    # Also clean up when the terminal closes or the launcher is stopped.
    signal.signal(signal.SIGHUP, signal.default_int_handler)
    signal.signal(signal.SIGTERM, signal.default_int_handler)
    main()
