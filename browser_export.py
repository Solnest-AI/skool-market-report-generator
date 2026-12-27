"""Isolated local Chromium export. No account profile or remote assets."""

import os
import shutil
import struct
import subprocess
import tempfile
from pathlib import Path


def export(src, out):
    candidates = [
        os.getenv("BROWSER_BINARY"),
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
        "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
        shutil.which("google-chrome"),
        shutil.which("chromium"),
    ]
    for key in ("PROGRAMFILES", "PROGRAMFILES(X86)", "LOCALAPPDATA"):
        if os.environ.get(key):
            candidates.extend(
                str(Path(os.environ[key]) / k)
                for k in (
                    "Google/Chrome/Application/chrome.exe",
                    "Microsoft/Edge/Application/msedge.exe",
                )
            )
    exe = next((x for x in candidates if x and Path(x).is_file()), None)
    if not exe:
        raise SystemExit(
            "HTML saved. For export set BROWSER_BINARY to your Chrome or Edge executable."
        )
    png = out.suffix == ".png"
    options = (
        [
            "--window-size=1080,1350",
            "--force-device-scale-factor=1",
            "--screenshot=" + str(out),
        ]
        if png
        else ["--no-pdf-header-footer", "--print-to-pdf=" + str(out)]
    )
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        subprocess.run(
            [
                exe,
                "--headless",
                "--disable-background-networking",
                "--no-first-run",
                "--disable-extensions",
                "--disable-sync",
                "--user-data-dir=" + tmp,
                *options,
                src.as_uri(),
            ],
            timeout=60,
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
    if not out.is_file() or not out.stat().st_size:
        raise ValueError("Export failed. HTML retained.")
    if png and struct.unpack(">II", out.read_bytes()[16:24]) != (1080, 1350):
        raise ValueError("Unexpected PNG dimensions")
    print(out)
