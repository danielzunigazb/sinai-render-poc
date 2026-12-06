"""Contact sheet of frames: python -I scripts/contact.py <dir> <out.jpg> [frames=0,36,72,108,144,179]"""
import sys, os
from PIL import Image
d, o = sys.argv[1], sys.argv[2]; fs = [int(x) for x in (sys.argv[3] if len(sys.argv) > 3 else '0,36,72,108,144,179').split(',')]
W, H = 480, 270; cols = 3; sh = Image.new('RGB', (W * cols, H * ((len(fs) + cols - 1) // cols)))
for i, k in enumerate(fs): sh.paste(Image.open(os.path.join(d, f'frame_{k:04d}.png')).convert('RGB').resize((W, H)), ((i % cols) * W, (i // cols) * H))
sh.save(o, quality=85)
