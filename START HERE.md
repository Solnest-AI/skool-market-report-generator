# Your quarterly report

Run `python -B report.py example.json --pdf` for a seven-page sample. Expect CAD 124,740 room revenue, 66% occupancy and CAD 138.60 per offered night. HTML always works without the PDF flag.

## Use your numbers

Copy example.json into private/ with a new name. Replace the fictional content, brand, next question and contact. Use your own comparable homes and one authorized export or the [STR Connections Kit](https://github.com/Solnest-AI/skool-str-connections). Choose AirROI, AirDNA or Airbtics if available to you. A provider account can have usage fees. No account or token is required to render.

- Enter a numeric year, quarter from 1 through 4, same-home count and one currency. Use the same homes, currency and definition of revenue across years.
- Enter the three calendar months in order. Offered nights include booked nights. Exclude owner blocks from offered nights. Use room revenue only. Prior contains the same quarter last year's totals. Do not substitute estimated revenue for realized revenue without labelling the source and basis.
- Add the market, segment and source, including dates and limitations. Use short labels and keep context, source and next under 260 characters each. If a month is missing, stop and obtain it. Zero is a measured value.
- Run `python -B report.py private/quarter.json --pdf` using your filename. Review all seven pages in the new output folder. Check page breaks with your own labels, compare to your provider and verify contact details before distributing.

The tool calculates from totals. It reports unavailable where division would be undefined. Per-home figures describe the group. They cannot forecast an owner's income. No scheduled jobs, uploads or sends.

The first export uses uv to fetch reportlab==5.1.3 and its dependencies from PyPI. Rendering runs locally. No browser or keychain access is needed. Omit the export flag for standard-library HTML only.
