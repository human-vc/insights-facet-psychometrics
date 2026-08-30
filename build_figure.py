import subprocess
from PIL import Image

DPI = 400

subprocess.run(["tectonic", "-X", "compile", "figure.tex", "--outdir", "."], check=True)
subprocess.run(["pdftocairo", "-png", "-r", str(DPI), "-singlefile",
                "figure.pdf", "figure"], check=True)

im = Image.open("figure.png").convert("RGBA")
flat = Image.new("RGB", im.size, (255, 255, 255))
flat.paste(im, mask=im.split()[3])
flat.save("figure.png")
print(f"figure.png {flat.size[0]}x{flat.size[1]} {flat.mode} at {DPI}dpi corner={flat.getpixel((5,5))}")
