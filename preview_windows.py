"""Run a single Notepad-only preview with the installed Freefall 0.3.0 runtime."""
import os
import secrets
import socket
import subprocess
import sys
import time
from pathlib import Path


def serve(port):
    import freefall
    if freefall.__version__ != "0.3.0":
        raise SystemExit("Expected Freefall 0.3.0. No changes made.")
    import freefall.providers
    here = Path(__file__).resolve().parent
    freefall.providers.__path__.insert(0, str(here / "src/freefall/providers"))
    from freefall.providers import chatgpt
    if Path(chatgpt.__file__).resolve() != here / "src/freefall/providers/chatgpt.py":
        raise SystemExit("Preview adapter missing. Extract the entire ZIP first.")
    exe = chatgpt.find_codex()
    if not exe:
        raise SystemExit("Could not verify WinGet Codex and folder permissions. Stopping.")
    print("Verified Codex location and permissions.", flush=True)
    from freefall.cli import main
    return main(["serve", "--port", port, "--provider", "chatgpt:",
                 "--decider", "local", "--only-named-hosted"])


def preview():
    client = Path(os.environ["ProgramFiles"]) / "Freefall/bin/freefall-windows.exe"
    if not client.is_file():
        raise SystemExit("Freefall Windows client missing.")
    env = {k: v for k, v in os.environ.items()
           if not k.startswith("FREEFALL_") and not k.endswith("_API_KEY")}
    env["FREEFALL_OWNER_TOKEN"] = secrets.token_hex(32)
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
    brain = subprocess.Popen([sys.executable, "-I", "-B", __file__, str(port)], env=env)
    try:
        for _ in range(60):
            if brain.poll() is not None:
                raise SystemExit("Freefall stopped before the test. Check the message above.")
            try:
                with socket.create_connection(("127.0.0.1", port), timeout=1):
                    break
            except OSError:
                time.sleep(0.5)
        else:
            raise SystemExit("Startup timed out.")
        print("Only a blank Notepad should be open in Notepad. Its contents may go to OpenAI.")
        if input("Type YES to preview, or Enter to cancel: ").strip() != "YES":
            return 0
        return subprocess.call([str(client), "--brain", f"ws://127.0.0.1:{port}/v1/session",
                                "--private", "notepad", "--mode", "dry-run", "--text",
                                "Plan how to type Hello in the blank Notepad document. Do not save."],
                               env=env)
    finally:
        if brain.poll() is None:
            brain.terminate()
        brain.wait()


if __name__ == "__main__":
    raise SystemExit(serve(sys.argv[1]) if len(sys.argv) == 2 else preview())
