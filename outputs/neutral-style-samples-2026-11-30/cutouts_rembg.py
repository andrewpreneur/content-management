import sys, os, numpy as np
from PIL import Image, ImageFilter
from rembg import new_session, remove
d, nums = sys.argv[1], [int(x) for x in open(sys.argv[2]).read().strip().split(',') if x]
s = new_session('u2net_human_seg')
for n in nums:
    out = f'{d}/c{n:04d}.webp'
    if os.path.exists(out): continue
    im = Image.open(f'{d}/f{n:04d}.jpg').convert('RGB')
    m = remove(im.resize((1280, 720)), session=s, only_mask=True).convert('L')
    a = m.resize((2560, 1440), Image.BILINEAR).filter(ImageFilter.GaussianBlur(2))
    big = im.resize((2560, 1440), Image.LANCZOS); big.putalpha(a); big.save(out, 'WEBP', quality=86)
print('cutouts', len(nums))
