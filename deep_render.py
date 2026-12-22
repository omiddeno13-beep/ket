# -*- coding: utf-8 -*-
"""Renderer for the detailed country chapters stored in deep/NN_*.md.

File format (one file per country, NN = GDP rank):

    @@params        key/value table ("در یک نگاه")
    @@forces        armed forces, covered population
    @@history       history and legal basis (+ timeline table)
    @@eligibility   entitlement conditions and exit routes
    @@calc          benefit calculation in detail
    @@curve         optional chart: "years | percent" lines, optional "note:" line;
                    a "unit: ..." line switches to non-percent values (e.g. months),
                    a "title: ..." line overrides the chart title
    @@disability    disability, survivors and supplementary benefits
    @@indexation    indexation, taxation, re-employment, portability
    @@finance       financial position, statistics, sustainability
    @@governance    administration and oversight
    @@debates       controversies, pending reforms, outlook
    @@lessons       policy lessons
    @@sources       "n | title | url" lines, cited in text as [^n]

Markup inside sections: paragraphs separated by blank lines, "### " subheadings,
"- " bullets, "1. " numbered lists, "|" tables (first row = header), "> " note box,
"! " warning box, **bold**, `left-to-right text`, and [^n] citations.
"""
import html
import math
import pathlib
import re

HERE = pathlib.Path(__file__).resolve().parent
DEEP = HERE / "deep"

_FA = str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹")


def fa(s):
    return str(s).translate(_FA)


def esc(s):
    return html.escape(str(s), quote=True)


def inline(s):
    s = html.escape(s, quote=False)
    s = re.sub(r"`([^`]+)`", r'<bdi dir="ltr">\1</bdi>', s)
    s = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", s)

    def cite(m):
        nums = [n.strip() for n in re.split(r"[,،]", m.group(1)) if n.strip()]
        return '<sup class="cite">[%s]</sup>' % fa("،".join(nums))

    s = re.sub(r"\[\^([0-9۰-۹,، ]+)\]", cite, s)
    return s


def _cells(line):
    line = line.strip()
    if line.startswith("|"):
        line = line[1:]
    if line.endswith("|"):
        line = line[:-1]
    return [c.strip() for c in line.split("|")]


def blocks(lines, table_class="deep"):
    out, para, i, n = [], [], 0, len(lines)

    def flush():
        if para:
            out.append("<p>%s</p>" % inline(" ".join(para)))
            para.clear()

    while i < n:
        line = lines[i].rstrip()
        s = line.strip()
        if not s:
            flush()
            i += 1
            continue
        if s.startswith("### "):
            flush()
            out.append("<h4>%s</h4>" % inline(s[4:]))
            i += 1
            continue
        if s.startswith("|"):
            flush()
            rows = []
            while i < n and lines[i].strip().startswith("|"):
                r = _cells(lines[i])
                if not all(re.fullmatch(r":?-{2,}:?", c or "") for c in r):
                    rows.append(r)
                i += 1
            head, body = rows[0], rows[1:]
            t = ['<table class="%s"><thead><tr>' % table_class]
            t += ["<th>%s</th>" % inline(c) for c in head]
            t.append("</tr></thead><tbody>")
            for r in body:
                t.append("<tr>" + "".join("<td>%s</td>" % inline(c) for c in r) + "</tr>")
            t.append("</tbody></table>")
            out.append("".join(t))
            continue
        m_ul = s.startswith("- ")
        m_ol = re.match(r"^\d+\.\s+", s)
        if m_ul or m_ol:
            flush()
            tag = "ul" if m_ul else "ol"
            items = []
            while i < n:
                t = lines[i].strip()
                if tag == "ul" and t.startswith("- "):
                    items.append(t[2:])
                elif tag == "ol" and re.match(r"^\d+\.\s+", t):
                    items.append(re.sub(r"^\d+\.\s+", "", t))
                else:
                    break
                i += 1
            out.append("<%s>%s</%s>" % (tag, "".join("<li>%s</li>" % inline(x) for x in items), tag))
            continue
        if s.startswith("> ") or s.startswith("! "):
            flush()
            cls = "note" if s[0] == ">" else "warn"
            buf = []
            while i < n and lines[i].strip().startswith(s[0] + " "):
                buf.append(lines[i].strip()[2:])
                i += 1
            out.append('<div class="%s">%s</div>' % (cls, "<br/>".join(inline(x) for x in buf)))
            continue
        para.append(s)
        i += 1
    flush()
    return "".join(out)


def load(rank):
    matches = sorted(DEEP.glob("%02d_*.md" % rank))
    if not matches:
        return None
    text = matches[0].read_text(encoding="utf-8")
    sections, cur = {}, None
    for line in text.split("\n"):
        if line.startswith("@@"):
            cur = line[2:].strip()
            sections[cur] = []
        elif cur is not None:
            sections[cur].append(line)
    sources = []
    for line in sections.get("sources", []):
        parts = [p.strip() for p in line.split("|")]
        if len(parts) >= 3 and parts[0].isdigit():
            sources.append((int(parts[0]), "|".join(parts[1:-1]), parts[-1]))
    sections["_sources"] = sources
    sections["_file"] = matches[0].name
    return sections


def _num(v):
    if abs(v) >= 1000:
        txt = "{:,.0f}".format(v).replace(",", "\u066c")
    else:
        txt = ("%g" % round(v, 2)).replace(".", "\u066b")
    return fa(txt)


def curve_svg(lines, title):
    pts, note, unit = [], "", None
    for line in lines:
        s = line.strip()
        if s.startswith("note:"):
            note = s[5:].strip()
        elif s.startswith("unit:"):
            unit = s[5:].strip()
        elif s.startswith("title:"):
            title = s[6:].strip()
        elif "|" in s:
            a, b = [x.strip() for x in s.split("|", 1)]
            pts.append((a, float(b)))
    if not pts:
        return ""
    W, H = 760, 250
    left, right, top, bottom = 40, 20, 40, 48
    top_v = max(v for _, v in pts)
    # percent charts use a 0-100 axis, except when every value is small (e.g. conversion coefficients)
    scaled = bool(unit) or top_v < 20
    vmax = top_v if unit else math.ceil(top_v) if scaled else max(100.0, top_v)
    plot_w, plot_h = W - left - right, H - top - bottom
    step = plot_w / len(pts)
    bw = min(58, step * 0.62)
    s = ['<svg viewBox="0 0 %d %d" xmlns="http://www.w3.org/2000/svg">' % (W, H)]
    s.append('<text x="%d" y="20" text-anchor="middle" font-size="14" font-weight="bold" fill="#0f2a44">%s</text>' % (W // 2, esc(title)))
    if scaled:
        grid = [vmax * k / 4 for k in range(5)]
    else:
        grid = range(0, int(vmax) + 1, 100 if vmax > 200 else 50 if vmax > 100 else 25)
    for g in grid:
        y = top + plot_h * (1 - g / vmax)
        s.append('<line x1="%d" y1="%.1f" x2="%d" y2="%.1f" stroke="#dde6f0"/>' % (left, y, W - right, y))
        label = _num(g) if unit else _num(g) + "\u066a"
        s.append('<text x="%d" y="%.1f" text-anchor="start" direction="ltr" font-size="10" fill="#7b8aa0">%s</text>' % (4, y + 3, label))
    for i, (lab, v) in enumerate(pts):
        # right-to-left: first point on the right
        cx = W - right - step * (i + 0.5)
        h = plot_h * v / vmax
        y = top + plot_h - h
        s.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="4" fill="#14507a"/>' % (cx - bw / 2, y, bw, h))
        val = _num(v) + (" " + unit if unit else "\u066a")
        s.append('<text x="%.1f" y="%.1f" text-anchor="middle" direction="rtl" font-size="11.5" font-weight="bold" fill="#14507a">%s</text>' % (cx, y - 5, esc(val)))
        s.append('<text x="%.1f" y="%d" text-anchor="middle" font-size="11" fill="#333">%s</text>' % (cx, H - bottom + 16, esc(fa(lab))))
    if note:
        s.append('<text x="%d" y="%d" text-anchor="middle" font-size="10.5" fill="#666">%s</text>' % (W // 2, H - 8, esc(note)))
    s.append("</svg>")
    return "".join(s)
