"""Draw a print edition from the same escaped sections as the HTML edition."""

from html import unescape
from pathlib import Path
import sys, re
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.utils import simpleSplit
from reportlab.lib.colors import HexColor


def export(src):
    dest = src.with_suffix(".pdf")
    pdf = canvas.Canvas(str(dest), pagesize=A4)
    pdf.setTitle("Quarterly market report")
    w, h = A4

    def clean(v):
        return " ".join(unescape(re.sub("<[^>]*>", " ", v)).split()).replace("→", "to")

    sections = re.findall(
        "<section>(.*?)</section>", src.read_text(encoding="utf8"), re.S
    )
    if len(sections) != 7:
        raise ValueError("Expected seven sections")
    for num, section in enumerate(sections, 1):
        dark = num in (1, 7)
        ink = HexColor("#fffdf7" if dark else "#10393b")
        gold = HexColor("#eebd82" if dark else "#91551d")
        pdf.setFillColor(HexColor("#10393b" if dark else "#fffdf7"))
        pdf.rect(0, 0, w, h, stroke=0, fill=1)
        y = h - 62
        for tag, value in re.findall(
            r"<(header|small|h1|h2|article|p|footer)>(.*?)</\1>", section, re.S
        ):
            t = clean(value)
            if tag == "p":
                left, right = value.split("<b>")
                pdf.setStrokeColor(gold)
                pdf.line(54, y + 14, w - 54, y + 14)
                pdf.setFillColor(ink)
                pdf.setFont("Helvetica", 13)
                pdf.drawString(54, y - 9, clean(left))
                pdf.setFont("Helvetica-Bold", 13)
                pdf.drawRightString(w - 54, y - 9, clean(right))
                y -= 53
                continue
            face, size, gap = {
                "header": ("Helvetica-Bold", 10, 95 if num == 1 else 64),
                "small": ("Helvetica-Bold", 12, 32),
                "h1": ("Times-Roman", 41, 22),
                "h2": ("Times-Roman", 24, 23),
                "article": ("Helvetica", 14, 25),
                "footer": ("Helvetica-Bold", 10, 0),
            }[tag]
            if tag == "footer":
                if y < 48:
                    raise ValueError("Shorten the text for page " + str(num))
                y = 40
            pdf.setFillColor(gold if tag in ("header", "small", "footer") else ink)
            if tag in ("header", "small", "footer"):
                t = t.upper()
            lines = simpleSplit(t, face, size, w - 108)
            pdf.setFont(face, size)
            for line in lines:
                if pdf.stringWidth(line, face, size) > w - 108:
                    raise ValueError("Shorten long words on page " + str(num))
                pdf.drawString(54, y, line)
                y -= size * 1.32
            y -= gap
        pdf.showPage()
    pdf.save()
    print(dest)


if __name__ == "__main__":
    export(Path(sys.argv[1]))
