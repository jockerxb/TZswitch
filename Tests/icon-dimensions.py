"""Validate the supplied macOS icon without modifying its artwork."""
from pathlib import Path
import struct

root = Path(__file__).resolve().parents[1]
data = (root / "Assets/TZswitch.icns").read_bytes()
assert data[:4] == b"icns"
assert struct.unpack_from(">I", data, 4)[0] == len(data)
expected = {b"icp4": 16, b"icp5": 32, b"icp6": 64, b"ic07": 128, b"ic08": 256,
            b"ic09": 512, b"ic10": 1024, b"ic11": 32, b"ic12": 64, b"ic13": 256, b"ic14": 512}
seen = set()
cursor = 8
while cursor < len(data):
    code, length = struct.unpack_from(">4sI", data, cursor)
    assert 8 < length <= len(data) - cursor, (code, length)
    png = data[cursor + 8:cursor + length]
    assert png[:8] == b"\x89PNG\r\n\x1a\n" and png[12:16] == b"IHDR", code
    width, height = struct.unpack_from(">II", png, 16)
    assert width == height == expected[code] and code not in seen, (code, width, height)
    seen.add(code)
    cursor += length
assert seen == set(expected)
print("PASS native app icon contains all 11 representations from 16 to 1024 px")
