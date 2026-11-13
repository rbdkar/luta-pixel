import sys
from PIL import Image, ImageDraw
def sheet(path, fw, fh, out, cols=12, scale=4, frames=None):
    im = Image.open(path).convert('RGBA')
    n = im.width // fw
    frames = frames if frames is not None else list(range(n))
    rows = (len(frames) + cols - 1) // cols
    o = Image.new('RGBA', (cols * (fw * scale + 6), rows * (fh * scale + 16)), (60, 80, 110, 255))
    dr = ImageDraw.Draw(o)
    for i, f in enumerate(frames):
        x = (i % cols) * (fw * scale + 6); y = (i // cols) * (fh * scale + 16)
        o.alpha_composite(im.crop((f * fw, 0, (f + 1) * fw, fh)).resize((fw * scale, fh * scale), Image.NEAREST), (x, y + 14))
        dr.text((x + 2, y + 1), str(f), fill=(255, 255, 0, 255))
    o.save(out)
if __name__ == '__main__':
    sheet(sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4], cols=int(sys.argv[5]) if len(sys.argv) > 5 else 12)
