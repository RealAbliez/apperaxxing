#!/usr/bin/env python3
"""Turns gallery/site/ into a site that stands on its own, for any static host:  python3 kit/website.py NODE_DIR [https://address]
NODE_DIR holds node_modules with three, esbuild and the two @fontsource-variable fonts. Writes gallery/web/."""
import json, shutil, subprocess, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent.parent; SITE = HERE / "gallery/site"; WEB = HERE / "gallery/web"; NODE = Path(sys.argv[1]).resolve(); URL = sys.argv[2].rstrip("/") if len(sys.argv) > 2 else ""
WORDS = "Fifty printable fidget toys, each with a different mechanism, moving in 3D. Turn them round, slow them down and download the print files."
keep = WEB / ".vercel"; saved = {f.name: f.read_bytes() for f in keep.iterdir() if f.is_file()} if keep.exists() else {}
shutil.rmtree(WEB, ignore_errors=True); WEB.mkdir()
for d in ("glb", "poster", "print"): shutil.copytree(SITE / d, WEB / d)
shutil.copy(SITE / "toys.json", WEB); (WEB / "fonts").mkdir(); face = ""
for fam, var in (("Figtree", "300 900"), ("Gabarito", "400 900")):
    for sub, rng in (("latin-ext", "U+0100-02BA,U+1E00-1E9F,U+20A0-20C0"), ("latin", "U+0000-00FF,U+0131,U+0152-0153,U+02BB-02DC,U+2000-206F,U+20AC,U+2122,U+2191,U+2193,U+2212")):
        n = "%s-%s-wght-normal.woff2" % (fam.lower(), sub); shutil.copy(NODE / "node_modules/@fontsource-variable" / fam.lower() / "files" / n, WEB / "fonts" / n)
        face += "@font-face{font-family:%s;src:url(fonts/%s) format('woff2');font-weight:%s;font-display:swap;unicode-range:%s}\n" % (fam, n, var, rng)
src = NODE / "src"; shutil.rmtree(src, ignore_errors=True); src.mkdir()
for f in ("app.js", "look.js"): shutil.copy(SITE / f, src / f)
subprocess.run([str(NODE / "node_modules/.bin/esbuild"), str(src / "app.js"), "--bundle", "--splitting", "--format=esm", "--minify", "--target=es2022", "--legal-comments=eof", "--outdir=" + str(WEB)], check=True)
h = (SITE / "index.html").read_text(); lines = [l for l in h.split("\n") if not l.startswith(('<meta name="claude:', '<link rel="preconnect"', '<link rel="stylesheet"', '<script type="importmap"'))]; h = "\n".join(lines).replace("<style>", "<style>\n" + face, 1)
tags = '<meta name="description" content="%s">\n<meta property="og:title" content="Fifty fidget toys, all working">\n<meta property="og:description" content="%s">\n<meta property="og:type" content="website">\n<meta name="twitter:card" content="summary_large_image">\n<link rel="icon" href="icon.svg">\n' % (WORDS, WORDS)
if URL: tags += '<meta property="og:url" content="%s/">\n<meta property="og:image" content="%s/share.jpg">\n<meta property="og:image:width" content="1200">\n<meta property="og:image:height" content="630">\n' % (URL, URL)
(WEB / "index.html").write_text(h.replace("<style>", tags + "<style>", 1))
(WEB / "icon.svg").write_text('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32"><circle cx="16" cy="16" r="11" fill="none" stroke="#e2452c" stroke-width="7"/><circle cx="16" cy="16" r="4" fill="#17a596"/></svg>')
if (HERE / "gallery/share.jpg").exists(): shutil.copy(HERE / "gallery/share.jpg", WEB)
(WEB / "vercel.json").write_text(json.dumps({"$schema": "https://openapi.vercel.sh/vercel.json", "framework": None, "buildCommand": None, "installCommand": None, "outputDirectory": ".", "headers": [{"source": "/(glb|poster|print|fonts)/(.*)", "headers": [{"key": "Cache-Control", "value": "public, max-age=86400"}]}, {"source": "/(.*)", "headers": [{"key": "X-Content-Type-Options", "value": "nosniff"}]}]}, indent=1))
lic = "".join("%s\n\n%s\n\n" % (n, (NODE / "node_modules" / n / "LICENSE").read_text()) for n in ("three", "@fontsource-variable/figtree", "@fontsource-variable/gabarito")); (WEB / "licenses.txt").write_text(lic)
if saved: keep.mkdir(); [(keep / n).write_bytes(b) for n, b in saved.items()]
fs = [f for f in WEB.rglob("*") if f.is_file()]; print(len(fs), "files,", round(sum(f.stat().st_size for f in fs) / 1e6, 1), "MB")
