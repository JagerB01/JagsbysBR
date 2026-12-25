"""Build Averoth BR 1.1.18 (Worn and rarer Chipped rings only as loot) from the 1.1.17 mcaddon."""
import io, json, re, zipfile
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "Averoth_BR_1.1.17.mcaddon"
OUT = ROOT / "Averoth_BR_1.1.18.mcaddon"
OLD, NEW = (1, 1, 17), (1, 1, 18)

RING = re.compile(r"5fs_br:(rusted|cracked|worn|chipped|pristine)_ring_of_(\w+)$")
stats = Counter()

def load(data):
    text = data.decode("utf-8-sig")
    try:
        return json.loads(text)
    except ValueError:
        text = re.sub(r'("(?:\\.|[^"\\])*")|//[^\n]*|/\*.*?\*/', lambda m: m.group(1) or "", text, flags=re.S)
        return json.loads(re.sub(r",(\s*[}\]])", r"\1", text))

def dump(obj):
    return json.dumps(obj, indent=2, ensure_ascii=False).encode()

def sub1(text, old, new, count=1):
    found = text.count(old)
    assert found == count, (old, found)
    return text.replace(old, new)

def every(text, old, new):
    """Replace a guide line everywhere (some languages reuse the English text)."""
    assert old in text, old
    return text.replace(old, new)

def tier(entry):
    m = RING.match(entry.get("name", ""))
    return m.group(1) if m else None

def blank(entry):
    keep = {k: entry[k] for k in ("weight", "quality", "conditions") if k in entry}
    entry.clear()
    entry.update(type="empty", **keep)

def rebalance(name, doc):
    changed = 0
    for pool in doc.get("pools", []):
        entries = pool["entries"]
        if not any(tier(e) for e in entries):
            continue
        if name.endswith("redwood_sentinel_statue/chest.json"):
            # This chest offered Chipped but no Worn: its Cracked rings become Worn.
            for e in entries:
                if tier(e) == "cracked":
                    e["name"] = e["name"].replace("cracked_", "worn_")
                    stats["statue rings raised to worn"] += 1
                    changed += 1
        for e in entries:
            if tier(e) in ("rusted", "cracked", "pristine"):
                blank(e)
                stats["ring entries removed"] += 1
                changed += 1
        # Where Chipped is not already clearly rarer than Worn, make it a third as likely
        # per weight, moving the difference to "nothing" so other odds stay the same.
        worn = sum(e.get("weight", 1) for e in entries if tier(e) == "worn")
        chipped = sum(e.get("weight", 1) for e in entries if tier(e) == "chipped")
        if chipped and chipped * 2 > worn:
            for e in entries:
                e["weight"] = e.get("weight", 1) * (1 if tier(e) == "chipped" else 3)
            entries.append({"type": "empty", "weight": chipped * 2})
            stats["pools with chipped made rarer"] += 1
            changed += 1
    return changed

def patch(pack, name, data):
    if pack == "BR_BP" and name.startswith("loot_tables/") and name.endswith(".json"):
        doc = load(data)
        return dump(doc) if rebalance(name, doc) else data
    return data

def bump(data):
    def walk(node):
        if isinstance(node, dict):
            return {k: (list(NEW) if k == "version" and v == list(OLD)
                        else ".".join(map(str, NEW)) if k == "version" and v == ".".join(map(str, OLD))
                        else walk(v)) for k, v in node.items()}
        return [walk(v) for v in node] if isinstance(node, list) else node
    return dump(walk(load(data)))

def main():
    source = zipfile.ZipFile(SRC)
    with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as out:
        for pack_file in source.namelist():
            pack = pack_file[:-len(".mcpack")]
            inner = zipfile.ZipFile(io.BytesIO(source.read(pack_file)))
            buf = io.BytesIO()
            with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
                for info in inner.infolist():
                    data = inner.read(info)
                    if not info.is_dir():
                        data = patch(pack, info.filename, data)
                    if data is None:
                        continue
                    if info.filename == "manifest.json":
                        data = bump(data)
                    z.writestr(info.filename, data)
            out.writestr(pack_file, buf.getvalue())
    print(dict(stats), OUT.stat().st_size)

main()
