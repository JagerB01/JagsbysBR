"""Icon and glow frames of Jagsby's Brewbook. Run from this folder; writes art/1.1.46."""
from pathlib import Path
import numpy as np
from brewbook import C_, Image
OUT = Path(__file__).resolve().parents[1] / "1.1.46"
a = C_()
a.im(sat=1.15, pulse=.35).save(OUT / "brewbook.png")  # the still icon, lit
frames = [np.asarray(a.im(sat=1.15, pulse=p)) for p in (-1, -.55, -.1, .35, .75, 1)]
assert all((f[..., 3] == frames[0][..., 3]).all() for f in frames)
for i, f in enumerate(frames):
    Image.fromarray(f).save(OUT / f"glow_{i}.png")
solid = frames[0][..., 3].reshape(16, 4, 16, 4).max((1, 3))  # coarse outline that covers every pixel
shape = np.zeros((16, 16, 4), np.uint8); shape[solid > 0] = (40, 30, 70, 255)
Image.fromarray(shape).save(OUT / "shape.png")
s = Image.new("RGBA", (6 * 260, 260), (58, 58, 64, 255))
for i, f in enumerate(frames): s.alpha_composite(Image.fromarray(f).resize((256, 256), 0), (i * 260, 2))
s.save("/tmp/claude-0/s/566029541852/scratchpad/logo/glow.png")
