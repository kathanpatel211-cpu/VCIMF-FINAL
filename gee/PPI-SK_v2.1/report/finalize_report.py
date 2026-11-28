"""Build the report end to end: HTML -> PDF (two passes for the contents), raster cover, safe merge, blank-space audit.
Usage: python finalize_report.py WORK_DIR OUT_PDF"""
import json
import re
import subprocess
import sys
from pathlib import Path

import pymupdf

work, out = Path(sys.argv[1]), Path(sys.argv[2])
here = Path(__file__).resolve().parent


def build():
    subprocess.run([sys.executable, str(here / "build_report.py"), str(work)], check=True, capture_output=True)
    subprocess.run(["node", str(here / "render_report.js"), str(work)], check=True)


def page_map():
    d = pymupdf.open(str(work / "body.pdf"))
    pages = {}
    for i, pg in enumerate(d):
        for m in re.findall(r"@@(\w+)@@", pg.get_text()):
            pages.setdefault(m, i + 1)
    return pages


(work / "pages.json").unlink(missing_ok=True)
build()
pages = page_map()
(work / "pages.json").write_text(json.dumps(pages))
build()
assert page_map() == pages, "page numbers moved between passes"

# cover as one 300 dpi image: identical in every PDF viewer
cov = pymupdf.open(str(work / "cover.pdf"))
pix = cov[0].get_pixmap(dpi=300)
img = pix.tobytes("jpeg", jpg_quality=92)
doc = pymupdf.open()
pg = doc.new_page(width=cov[0].rect.width, height=cov[0].rect.height)
pg.insert_image(pg.rect, stream=img)
body = pymupdf.open(str(work / "body.pdf"))
doc.insert_pdf(body)
doc.set_metadata({"title": "Satellite-Guided Forest Restoration Planning: FRPIM, Van Punarjeevan Atlas and VanDrishti, Sub-division 2, Sabarkantha",
                  "author": "Kathan H. Patel, ACF (Trainee), CASFOS Coimbatore", "subject": "Project report, Volume I"})
doc.save(str(out), deflate=True)

# blank-space audit (body pages)
H = body[0].rect.height
for i, p in enumerate(body):
    ys = [b[3] for b in p.get_text("blocks") if b[3] < H - 50 and "@@" not in b[4]]
    ys += [r.y1 for im in p.get_images() for r in p.get_image_rects(im[0])]
    ys += [dr["rect"].y1 for dr in p.get_drawings() if dr["rect"].y1 < H - 50]
    blank = (H - 48 - (max(ys) if ys else 0)) / H * 297
    if blank > 30:
        print(f"page {i + 1}: {blank:.0f} mm blank")
print("pages", doc.page_count, "size MB", round(out.stat().st_size / 1e6, 1), pages)
