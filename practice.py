from report import Path, json, render, totals

d = json.loads(Path(__file__).with_name("example.json").read_text())
_, a, b = totals(d)
assert (a["revenue"], a["occ"], a["adr"], a["revpan"]) == (124740, 66, 210, 138.6)
assert b["revpan"] == 120 and render(d).count("<section>") == 7
assert "Unavailable" in render(dict(d, prior=dict(booked=0, offered=0, revenue=0)))
for case in [
    dict(d, months=d["months"][:2]),
    dict(d, prior=dict(booked=11, offered=10, revenue=35)),
]:
    try:
        totals(case)
    except ValueError:
        continue
    raise AssertionError("Invalid totals accepted")
print(
    "PASS. Seven sections. 66% occupancy, CAD 210 daily rate, CAD 138.60 per offered night."
)
