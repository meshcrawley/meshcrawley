#!/usr/bin/env python3
"""Print web pages to PDF with headless Firefox, through its Marionette
remote-control protocol. Standard library only.

Usage: python3 tools/print-pdf.py <url> <width-mm> <height-mm> <pages> <out.pdf> [...]
<pages> is "all" or a range like "2" or "1-3". Repeat the five arguments for
more files. Set FIREFOX=/path/to/firefox to use another Firefox binary.
"""
from __future__ import annotations

import base64
import json
import os
import re
import shutil
import socket
import subprocess
import sys
import tempfile
import time

FIREFOX = os.environ.get("FIREFOX", "/Applications/Firefox.app/Contents/MacOS/firefox")
PORT = int(os.environ.get("MARIONETTE_PORT", "2829"))


class Marionette:
    def __init__(self, sock: socket.socket) -> None:
        self.sock = sock
        self.msg_id = 0
        self._recv()  # Server hello.

    def _recv(self):
        length = b""
        while not length.endswith(b":"):
            chunk = self.sock.recv(1)
            if not chunk:
                raise ConnectionError("Marionette closed the connection")
            length += chunk
        size, data = int(length[:-1]), b""
        while len(data) < size:
            chunk = self.sock.recv(size - len(data))
            if not chunk:
                raise ConnectionError("Marionette closed the connection")
            data += chunk
        return json.loads(data)

    def cmd(self, name: str, params: dict | None = None):
        self.msg_id += 1
        data = json.dumps([0, self.msg_id, name, params or {}]).encode()
        self.sock.sendall(str(len(data)).encode() + b":" + data)
        _, _, error, result = self._recv()
        if error:
            raise RuntimeError(f"{name}: {error.get('message', error)}")
        return result


def main() -> None:
    args = sys.argv[1:]
    if not args or len(args) % 5:
        sys.exit(__doc__)
    jobs = [args[i:i + 5] for i in range(0, len(args), 5)]

    profile = tempfile.mkdtemp()
    with open(os.path.join(profile, "user.js"), "w") as f:
        f.write(f'user_pref("marionette.port", {PORT});\n')
    firefox = subprocess.Popen(
        [FIREFOX, "--headless", "--marionette", "--no-remote", "--profile", profile],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    try:
        for _ in range(150):
            try:
                sock = socket.create_connection(("127.0.0.1", PORT), timeout=30)
                break
            except OSError:
                time.sleep(0.2)
        else:
            sys.exit("Firefox's Marionette server didn't start")
        m = Marionette(sock)
        m.cmd("WebDriver:NewSession", {"capabilities": {}})
        for url, width, height, pages, out in jobs:
            m.cmd("WebDriver:Navigate", {"url": url})
            # Wait for web fonts.
            m.cmd("WebDriver:ExecuteAsyncScript", {
                "script": "const done = arguments[arguments.length - 1]; document.fonts.ready.then(() => done(true));",
                "args": [],
            })
            # A CSS @page size on the page takes priority over this one.
            params = {
                "page": {"width": float(width) / 10, "height": float(height) / 10},  # cm
                "margin": {"top": 0, "bottom": 0, "left": 0, "right": 0},
                "background": True,
                "shrinkToFit": False,
            }
            if pages != "all":
                params["pageRanges"] = [pages]
            pdf = m.cmd("WebDriver:Print", params)["value"]
            data = base64.b64decode(pdf)
            # Fixed dates and document ID, at the same byte length.
            data = re.sub(rb"(/(?:CreationDate|ModDate)\s*\(D:)\d{14}", rb"\g<1>20260101000000", data)
            data = re.sub(rb"(/ID\s*\[\s*<)([0-9A-Fa-f]+)(>\s*<)([0-9A-Fa-f]+)(>)",
                          lambda m: m[1] + b"0" * len(m[2]) + m[3] + b"0" * len(m[4]) + m[5], data)
            with open(out, "wb") as f:
                f.write(data)
            print(f"pdf: {out}")
        sock.close()
    finally:
        firefox.terminate()
        firefox.wait()
        shutil.rmtree(profile, ignore_errors=True)


if __name__ == "__main__":
    main()
