import sys
from PIL import Image
src, prefix = sys.argv[1], sys.argv[2]
im = Image.open(src).convert('L')
for i, r in enumerate(sys.argv[3:], 1):
    y0, y1 = map(int, r.split(':'))
    c = im.crop((150, y0, 2350, y1))
    c = c.resize((int(c.width*0.75), int(c.height*0.75)), Image.LANCZOS)
    c.save(f"{prefix}_s{i}.png")
