"""Complete ordered mask reports. Baseline, deliberately simple."""


def analyze(pages, masks, width=32):
    output = []
    for page in pages:
        reports = []
        for mask in masks:
            rows = []
            count = 0
            for start in range(0, len(page), width):
                row = 0
                for x in range(width):
                    if page[start + x] & mask:
                        row |= 1 << x
                        count += 1
                rows.append(row)
            reports.append((count, tuple(rows)))
        output.append(tuple(reports))
    return tuple(output)
