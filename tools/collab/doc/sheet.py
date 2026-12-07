import sys, glob, subprocess, pathlib, tempfile
from PIL import Image
pdf, out, dpi = sys.argv[1], sys.argv[2], (sys.argv[3] if len(sys.argv) > 3 else '45')
d = tempfile.mkdtemp()
subprocess.run(['pdftoppm', '-r', dpi, '-png', pdf, d + '/p'], check=True)
ims = [Image.open(f) for f in sorted(glob.glob(d + '/p-*.png'))]
w, h = ims[0].size; cols = min(6, len(ims)); rows = (len(ims) + cols - 1) // cols
s = Image.new('RGB', (w * cols, h * rows), 'white')
for i, im in enumerate(ims): s.paste(im, ((i % cols) * w, (i // cols) * h))
s.save(out); print(len(ims), 'pages')
