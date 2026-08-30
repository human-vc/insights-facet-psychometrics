import subprocess
from PIL import Image

DPI = 400
OBS = "(1,10.455) (2,1.697) (3,1.061) (4,0.942) (5,0.684) (6,0.429) (7,0.344) (8,0.302)"
RAN = "(1,1.130) (2,1.102) (3,1.083) (4,1.067) (5,1.053) (6,1.040) (7,1.027) (8,1.016)"

THEMES = {
    "light": dict(bg="FFFFFF", fg="000000", c1="0072B2", c2="D55E00"),
    "dark": dict(bg="0D1117", fg="E6EDF3", c1="56B4E9", c2="E69F00"),
}

TEMPLATE = r"""\documentclass[11pt,border=6pt]{standalone}
\usepackage{tikz}
\usepackage{pgfplots}
\pgfplotsset{compat=1.18}
\definecolor{bg}{HTML}{%(bg)s}
\definecolor{fg}{HTML}{%(fg)s}
\definecolor{cONE}{HTML}{%(c1)s}
\definecolor{cTWO}{HTML}{%(c2)s}
\pgfplotsset{
  causalre/.style={
    axis lines*=left,
    tick align=outside, tick pos=left,
    axis line style={fg}, tick style={fg},
    label style={font=\small, fg},
    tick label style={font=\scriptsize, fg},
    legend style={font=\scriptsize, draw=none, fill=none, row sep=1pt, text=fg},
    every axis plot/.append style={thick},
  },
  causalre wide/.style={ causalre, width=11cm, height=4.6cm },
}
\pagecolor{bg}
\begin{document}
\begin{tikzpicture}
  \begin{axis}[causalre wide,
    xmin=0.5, xmax=8.5, xtick={1,2,3,4,5,6,7,8}, xlabel={factor},
    ymode=log, ymin=0.25, ymax=14, ytick={0.25,0.5,1,2,4,8},
    yticklabels={0.25,0.5,1,2,4,8}, ylabel={eigenvalue},
    legend style={at={(0.5,-0.34)}, anchor=north}, legend columns=2]
    \addplot[cONE, line width=1.0pt, mark=*, mark size=1.4pt] coordinates {%(obs)s};
    \addlegendentry{observed}
    \addplot[cTWO, dashed, line width=1.0pt, mark=square*, mark size=1.4pt] coordinates {%(ran)s};
    \addlegendentry{95th percentile of random data}
  \end{axis}
\end{tikzpicture}
\end{document}
"""

for name, t in THEMES.items():
    stem = f"figure-{name}"
    open(f"{stem}.tex", "w").write(TEMPLATE % dict(t, obs=OBS, ran=RAN))
    subprocess.run(["tectonic", "-X", "compile", f"{stem}.tex", "--outdir", "."],
                   check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    subprocess.run(["pdftocairo", "-png", "-r", str(DPI), "-singlefile",
                    f"{stem}.pdf", stem], check=True)
    im = Image.open(f"{stem}.png").convert("RGBA")
    flat = Image.new("RGB", im.size, tuple(int(t["bg"][i:i+2], 16) for i in (0, 2, 4)))
    flat.paste(im, mask=im.split()[3])
    flat.save(f"{stem}.png")
    print(f"{stem}.png  {flat.size[0]}x{flat.size[1]}  bg={flat.getpixel((5,5))}")
