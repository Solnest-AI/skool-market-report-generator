"""Quarterly, like-for-like report. Revenue excludes tax and separate fees."""

import argparse
import subprocess
import calendar
import json
import math
import os
import re
import tempfile
from html import escape
from pathlib import Path


def ratio(a, b):
    return a / b if b else None


def metrics(r):
    a, b, v = r["offered"], r["booked"], r["revenue"]
    if (
        type(a) != int
        or type(b) != int
        or not 0 <= b <= a
        or type(v) not in (int, float)
        or not math.isfinite(v)
        or v < 0
        or (not b and v)
    ):
        raise ValueError("Invalid nights or revenue.")
    return dict(r, occ=ratio(b * 100, a), adr=ratio(v, b), revpan=ratio(v, a))


def totals(d):
    y, q, n = d["year"], d["quarter"], d["homes"]
    if (
        any(type(k) != int for k in (y, q, n))
        or y < 1901
        or y > 9999
        or not 1 <= q <= 4
        or n < 1
    ):
        raise ValueError("Check year, quarter and home count.")
    if not isinstance(d["currency"], str) or not re.fullmatch(
        "[A-Z]{3}", d["currency"]
    ):
        raise ValueError("Use a three-letter currency.")
    for k in ["market", "segment", "source", "brand", "contact", "context", "next"]:
        if (
            not isinstance(d[k], str)
            or not d[k].strip()
            or len(d[k]) > (260 if k in ["source", "context", "next"] else 64)
        ):
            raise ValueError("Check the length of " + k)
    months = [metrics(r) for r in d["months"]]
    if [r["month"] for r in months] != list(range(3 * q - 2, 3 * q + 1)):
        raise ValueError("Supply all three consecutive months in order.")
    for r in months:
        if r["offered"] > calendar.monthrange(y, r["month"])[1] * n:
            raise ValueError("Too many offered nights for the home count.")
    prior = metrics(d["prior"])
    if prior["offered"] > sum(
        calendar.monthrange(y - 1, r["month"])[1] * n for r in months
    ):
        raise ValueError("Check prior nights and comparable homes.")
    return (
        months,
        metrics(
            {k: sum(r[k] for r in months) for k in ["offered", "booked", "revenue"]}
        ),
        prior,
    )


def fmt(n, s=""):
    return "Unavailable" if n is None else f"{n:,.2f}" + s


def delta(a, b, k, points=False):
    x, y = a[k], b[k]
    if x is None or y is None or (not points and y == 0):
        return "Unavailable"
    return f"{x - y:+.2f} pp" if points else f"{(x / y - 1) * 100:+.2f}%"


def render(d):
    months, a, b = totals(d)
    brand, market, segment, source, context, contact, question = [
        escape(d[k])
        for k in ("brand", "market", "segment", "source", "context", "contact", "next")
    ]
    y, q, n, c = d["year"], d["quarter"], d["homes"], d["currency"]
    pages = []

    def page(k, t, body):
        pages.append(
            f"<section><header>{brand} &nbsp; / &nbsp; Q{q} {y} · {c}</header><small>{k}</small><h1>{t}</h1>{body}<footer>{market} &nbsp; / &nbsp; {len(pages) + 1:02} &nbsp; / &nbsp; 07</footer></section>"
        )

    def rows(items):
        return "".join(f"<p>{k}<b>{v}</b></p>" for k, v in items)

    page(
        "Quarterly market report",
        market,
        f"<h2>{segment}</h2><article>{source}</article>",
    )
    page(
        "01 / Overview",
        "The quarter",
        rows(
            [
                ("Room revenue", fmt(a["revenue"])),
                ("Offered nights", a["offered"]),
                ("Booked nights", a["booked"]),
                ("Occupancy", fmt(a["occ"], "%")),
                ("Average daily rate", fmt(a["adr"])),
                ("Revenue per offered night", fmt(a["revpan"])),
            ]
        ),
    )
    peak = max(r["revenue"] for r in months) or 1
    page(
        "02 / Monthly detail",
        "Three months",
        "".join(
            f"""<p>{calendar.month_name[r["month"]]}<b>{fmt(r["revenue"])}</b></p><div style="width:{100 * r["revenue"] / peak:.2f}%"></div><article>{r["booked"]} / {r["offered"]} nights · {fmt(r["occ"], "%")} occupied · ADR {fmt(r["adr"])}</article>"""
            for r in months
        ),
    )
    labels = [
        ("Room revenue", "revenue"),
        ("Occupancy %", "occ"),
        ("Daily rate", "adr"),
        ("Per offered night", "revpan"),
    ]
    page(
        "03 / Same quarter last year",
        "Year over year",
        f"<article>Q{q} {y - 1} to Q{q} {y}. Occupancy changes are in percentage points (pp).</article>"
        + rows(
            [
                (name, f"{fmt(b[k])} → {fmt(a[k])} &nbsp; {delta(a, b, k, k == 'occ')}")
                for name, k in labels
            ]
        ),
    )
    page(
        "04 / Comparable homes",
        "Per property",
        rows(
            [
                ("Homes", n),
                ("Average revenue", fmt(a["revenue"] / n)),
                ("Prior average", fmt(b["revenue"] / n)),
                ("Average booked nights", fmt(a["booked"] / n)),
            ]
        )
        + "<article>These averages describe this group. A particular home can have different availability and expenses.</article>",
    )
    page(
        "05 / Interpretation",
        "What changed?",
        f"""<h2>Occupancy {delta(a, b, "occ", True)}<br>Daily rate {delta(a, b, "adr")}</h2><article>{context}</article><article>{question}</article>""",
    )
    page(
        "06 / Method",
        "Read the numbers",
        f"<article>{source}</article><article>Offered nights include booked nights. Occupancy uses booked nights divided by offered nights. Average daily rate uses room revenue divided by booked nights. Unavailable means a comparison has no valid denominator.</article><h2>{contact}</h2>",
    )
    return """<!doctype html><meta charset="utf-8"><title>Quarterly market report</title><style>
 @page{size:A4;margin:0} *{box-sizing:border-box}body{margin:0;background:#dde8e5;color:#0b383b;font:17px Arial,sans-serif;print-color-adjust:exact}
 section{position:relative;width:210mm;height:297mm;padding:22mm;background:#fffdf7;margin:10px auto;overflow-wrap:anywhere}
 section:first-child,section:last-child{background:#10393b;color:white}header,footer,small{font:700 13px Arial;letter-spacing:2px;text-transform:uppercase}
 header{border-bottom:2px solid #ba8954;padding-bottom:18px;margin-bottom:70px}footer{position:absolute;bottom:20mm}
 h1{font:54px/1.08 Georgia,serif;margin:22px 0 36px}h2{font:34px/1.25 Georgia,serif}article{line-height:1.55;margin:20px 0}
 p{padding:15px 0;border-top:1px solid #b4c7bd}b{float:right}div{height:10px;background:#b47835}
 @media print{section{margin:0;break-after:page}section:last-child{break-after:auto}}
 </style>""" + "".join(pages)


def run_export(target):
    subprocess.run(
        [
            "uv",
            "run",
            "--no-project",
            "--python",
            "3.13",
            "--with",
            "reportlab==5.1.3",
            "python",
            "-B",
            str(Path(__file__).resolve().with_name("local_export.py")),
            str(target),
        ],
        check=True,
    )


if __name__ == "__main__":
    os.umask(0o077)
    p = argparse.ArgumentParser()
    p.add_argument("file", type=Path)
    p.add_argument("--pdf", action="store_true")
    a = p.parse_args()
    html = render(json.loads(a.file.read_text(encoding="utf8")))
    Path("output").mkdir(exist_ok=True)
    folder = Path(tempfile.mkdtemp(prefix="report-", dir="output")).resolve()
    src = folder / "report.html"
    src.write_text(html, encoding="utf8")
    print(src)
    if a.pdf:
        run_export(src)
