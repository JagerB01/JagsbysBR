"""Compare two unpacked packs and prove each changed structure differs only by its marker. python3 check_markers.py <old bp> <new bp> <ns>"""
import sys, json
from io import BytesIO
from pathlib import Path
import numpy as np
from site_markers import Structure, skip
old, new, ns = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3]; n = 0
table = None
for f in sorted((new / "structures").rglob("*.mcstructure")):
    b = f.read_bytes()
    if f"{ns}:site_marker".encode() not in b and b"structure\x00" not in b[:0]:
        o = old / f.relative_to(new)
        if o.exists() and o.read_bytes() == b: continue
        if not Structure(b).packed: raise SystemExit(f"changed without a marker: {f}")
    s = Structure(b)
    if f"{ns}:site_marker" not in s.names(): continue
    base = old / f.relative_to(new)
    if not base.exists(): base = Path(str(base).rsplit("_site", 1)[0] + ".mcstructure")
    o = Structure(base.read_bytes()); assert o.size == s.size and s.palette[:-1] == o.palette
    d = np.argwhere(s.layers[0][1] != o.layers[0][1]); assert len(d) == 1 and s.layers[0][1][tuple(d[0])] == len(s.palette) - 1
    if len(s.layers) > 1: assert (s.layers[1][1] == o.layers[1][1]).all()
    r = BytesIO(bytes(s.raw)); assert r.read(1) == b"\n"; skip(r, 8); doc = skip(r, 10); assert not r.read()  # the whole file still parses
    x, y, z = map(int, d[0]); at = str((x * s.size[1] + y) * s.size[2] + z)
    data = (doc if not s.packed else doc)["structure"]["palette"]["default"]["block_position_data"] if "structure" in doc else doc["palette"]["default"]["block_position_data"]
    assert "tick_queue_data" in data[at], f; n += 1
print(ns, n, "marked structures, each differs by one cell")
