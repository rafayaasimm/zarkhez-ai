"""Read single files out of a large remote .zip without downloading all of it.

Uses HTTP Range requests: Python's zipfile only needs a seekable file, so we
give it one that fetches the bytes it asks for. Used by fetch_eval_images.py
to take a few licensed photos out of 0.5 to 1 GB dataset archives over a slow
connection.
"""

from __future__ import annotations

import io
import time
import urllib.request
import zipfile

UA = "zarkhez-eval-fetch/0.1"


class HttpRangeFile(io.RawIOBase):
    """A read-only, seekable file backed by HTTP Range requests."""

    def __init__(self, url: str, timeout: float = 60.0):
        self.url = url
        self.timeout = timeout
        self.pos = 0
        self.size = self._content_length()
        self.bytes_fetched = 0

    def _request(self, start: int, end: int) -> bytes:
        req = urllib.request.Request(self.url, headers={"Range": f"bytes={start}-{end}", "User-Agent": UA})
        for attempt in range(4):
            try:
                with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                    data = resp.read()
                self.bytes_fetched += len(data)
                return data
            except Exception:  # noqa: BLE001
                if attempt == 3:
                    raise
                time.sleep(2 * (attempt + 1))
        return b""

    def _content_length(self) -> int:
        req = urllib.request.Request(self.url, headers={"Range": "bytes=0-0", "User-Agent": UA})
        with urllib.request.urlopen(req, timeout=self.timeout) as resp:
            rng = resp.headers.get("Content-Range", "")
            if "/" not in rng:
                raise RuntimeError(f"server does not support Range requests: {self.url}")
            return int(rng.rsplit("/", 1)[1])

    def readable(self) -> bool:
        return True

    def seekable(self) -> bool:
        return True

    def tell(self) -> int:
        return self.pos

    def seek(self, offset: int, whence: int = io.SEEK_SET) -> int:
        if whence == io.SEEK_SET:
            self.pos = offset
        elif whence == io.SEEK_CUR:
            self.pos += offset
        else:
            self.pos = self.size + offset
        return self.pos

    def readinto(self, buffer) -> int:
        if self.pos >= self.size:
            return 0
        end = min(self.pos + len(buffer), self.size) - 1
        data = self._request(self.pos, end)
        buffer[: len(data)] = data
        self.pos += len(data)
        return len(data)


def open_remote_zip(url: str) -> tuple[zipfile.ZipFile, HttpRangeFile]:
    """Open a remote zip; only the central directory is downloaded."""
    raw = HttpRangeFile(url)
    return zipfile.ZipFile(io.BufferedReader(raw, buffer_size=1 << 20)), raw
