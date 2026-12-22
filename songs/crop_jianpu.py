import sys
from PIL import Image
src, prefix = sys.argv[1], sys.argv[2]
rows = [tuple(map(int, r.split(':'))) for r in sys.argv[3:]]
im = Image.open(src)
for i, (y0, y1) in enumerate(rows, 1):
    for tag, (x0, x1) in (('a', (90, 680)), ('b', (660, 1240))):
        c = im.crop((x0, y0, x1, y1))
        c = c.resize((int(c.width*2.2), int(c.height*2.2)), Image.LANCZOS)
        c.save(f"{prefix}_s{i}{tag}.png")
