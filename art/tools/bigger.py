"""The 13 sprites drawn for the collection, at 94% of the frame instead of 70% (Jags, 2026-12-28).
Same drawings: each is first checked against the picture in the packs. Run from this folder: bigger.py SHIPPED_FOLDER.
BR's go to art/1.1.54, the Myths and Magic and Underworld ones to art/1.1.54/other."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image
import last3, under  # first: the other modules change how these two draw, so they come in later

FILL, PULSE = .94, (-1, -.55, -.1, .35, .75, 1)
OUT, SHIPPED = Path(__file__).resolve().parents[1] / "1.1.54", Path(sys.argv[1])
(OUT / "other").mkdir(parents=True, exist_ok=True)
def same(im, name):
    old = np.asarray(Image.open(SHIPPED / f"{name}.png").convert("RGBA"))
    return im.size == old.shape[1::-1] and (np.asarray(im) == old).all()


def strip(a, **k):
    s = Image.new("RGBA", (64, 384))
    for i, p in enumerate(PULSE):
        s.paste(a.im(pulse=p, **k), (0, 64 * i))
    return s


def still(draw, name, folder):
    a = draw()
    assert same(a.im(), name), name
    a.im(fill=FILL).save(folder / f"{name}.png", optimize=True)


def glow(draw, name):
    a = draw()
    assert same(strip(a), name), name
    strip(a, fill=FILL).save(OUT / f"{name}.png", optimize=True)


still(under.heart_thorn, "withered_heart", OUT / "other")
glow(last3.scarab_disc, "mummified_pharoah_core")
glow(last3.oath_scroll, "pirate_captain_core")
import refined, fine, brewbook  # noqa: E402
still(refined.sigil, "triarch_sigil", OUT)
for f, n in ((refined.crest, "abyssal_crest"), (refined.hymn, "hymn_of_renewal"), (refined.ember, "ruinous_ember"), (refined.soul, "weeping_soul")):
    still(f, n, OUT / "other")
for f, n in ((refined.root, "ombari_core"), (fine.frenzied, "crystalline_berserker_core"), (fine.infernal, "malgoreth_core"), (fine.elder, "redwood_sentinel_core")):
    glow(f, n)
strip(brewbook.C_(), sat=1.15, fill=FILL).save(OUT / "brewbook.png", optimize=True)
