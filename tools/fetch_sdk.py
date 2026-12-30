#!/usr/bin/env python3
"""Fetch the F4HWN overlay-app SDK files into sdk/.

Temp 433 builds against the app ABI headers and packer published in
https://github.com/armel/uv-k1-k5v3-firmware-custom (Apache-2.0). They are not
part of this repository: this script downloads them from a pinned release tag
and checks each one against its git blob SHA-1.

When the folder sits in App/apps/ of the firmware tree, build.sh uses the
firmware's own copies instead and this script is not needed.
"""

import hashlib
import os
import sys
import urllib.request

TAG = "v8.0.0"
BASE = "https://raw.githubusercontent.com/armel/uv-k1-k5v3-firmware-custom/%s/App/apps/" % TAG

FILES = {
    "app_api.h": "959efd1dd02dbf7614531a555546b8591ca5e6f2",
    "app_overlay.h": "3099d745d0c0c71235b089f7c72cc98e81abd061",
    "app_assets.py": "e30ee6e6afb2f52a44f1f4a83a6eee84e011cf7b",
    "pack_app.py": "b48942bbfcbcb1bfd68d6fa11f4e3e38c4fa0ab6",
}

SDK = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "sdk")


def blob_sha1(data):
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


def main():
    os.makedirs(SDK, exist_ok=True)
    for name, sha1 in FILES.items():
        path = os.path.join(SDK, name)
        if os.path.exists(path):
            with open(path, "rb") as f:
                if blob_sha1(f.read()) == sha1:
                    continue
        with urllib.request.urlopen(BASE + name, timeout=30) as r:
            data = r.read()
        if blob_sha1(data) != sha1:
            sys.exit("SHA-1 mismatch: %s" % name)
        with open(path, "wb") as f:
            f.write(data)
    print("SDK %s: %d files ok in %s" % (TAG, len(FILES), os.path.normpath(SDK)))


if __name__ == "__main__":
    main()
