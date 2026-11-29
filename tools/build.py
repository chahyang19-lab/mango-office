"""Build index.html (PWA) and mango-office.html (single file) from template.html + gen_scene.py."""
import base64
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

import gen_scene  # noqa: E402  (builds the SVG on import)

tpl = open(os.path.join(HERE, "template.html"), encoding="utf-8").read()
scene = gen_scene.scene

html = tpl.replace("<!--SCENE-->", scene)

# ---- index.html: full app with manifest + service worker
open(os.path.join(ROOT, "index.html"), "w", encoding="utf-8").write(html)

# ---- mango-office.html: one self-contained file, icon inlined as a data URI
icon = open(os.path.join(ROOT, "icon.svg"), encoding="utf-8").read()
icon_b64 = base64.b64encode(icon.encode("utf-8")).decode("ascii")
png_b64 = base64.b64encode(open(os.path.join(ROOT, "icon-192.png"), "rb").read()).decode("ascii")
single = re.sub(
    r"<!--head-links-->.*?<!--/head-links-->",
    '<link rel="icon" type="image/svg+xml" href="data:image/svg+xml;base64,' + icon_b64 + '">\n'
    '<link rel="apple-touch-icon" href="data:image/png;base64,' + png_b64 + '">',
    html,
    flags=re.S,
)
single = re.sub(r"/\* sw:start \*/.*?/\* sw:end \*/", "/* (single-file version: no service worker) */", single, flags=re.S)
open(os.path.join(ROOT, "mango-office.html"), "w", encoding="utf-8").write(single)

print("index.html", os.path.getsize(os.path.join(ROOT, "index.html")))
print("mango-office.html", os.path.getsize(os.path.join(ROOT, "mango-office.html")))
