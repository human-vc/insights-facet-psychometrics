import subprocess
from PIL import Image

subprocess.run(["tectonic", "-X", "compile", "figure.tex", "--outdir", "."], check=True)
subprocess.run(["sips", "-s", "format", "png", "--resampleWidth", "1600",
                "figure.pdf", "--out", "figure.png"], check=True,
               stdout=subprocess.DEVNULL)

im = Image.open("figure.png").convert("RGBA")
flat = Image.new("RGB", im.size, (255, 255, 255))
flat.paste(im, mask=im.split()[3])
flat.save("figure.png")
print(f"figure.png {flat.size[0]}x{flat.size[1]} {flat.mode} corner={flat.getpixel((5,5))}")
