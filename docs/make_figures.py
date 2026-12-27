"""Draws the README figures (docs/figures/*.svg). The numbers come from metrics.json.

Usage:  python docs/make_figures.py
Run it again after retraining, so the pictures match the model.
"""

from __future__ import annotations

import json
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "docs" / "figures"
M = json.loads((ROOT / "metrics.json").read_text(encoding="utf-8"))

BG, CARD, LINE = "#0d0d10", "#17171b", "#34343c"
TEXT, MUTED = "#f1f1f3", "#a6a6b0"
ORANGE, TEAL, GREY = "#e76624", "#00a888", "#7d7d88"
SAFE, CAUTION, SPAM, DANGER = "#3ecf8e", "#f5b14c", "#ff8a5c", "#ff6159"
W = 1100

# Share of real scam reports caught before the real-world training (not kept in metrics.json).
BEFORE = {"banking": 0.764, "government": 0.702, "telecom": 0.695, "delivery": 0.616, "hey mum/dad": 0.612, "wrong number": 0.087}
NAMES = {"banking": "Fake bank messages", "government": "Fake government", "telecom": "Telecom / SIM", "delivery": "Fake delivery",
         "hey mum/dad": '"Hi Mum / Dad"', "wrong number": '"Wrong number" openers'}


def text(x, y, s, size=16, fill=TEXT, weight=400, anchor="start"):
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" font-weight="{weight}" text-anchor="{anchor}">{escape(str(s))}</text>'


def box(x, y, w, h, fill=CARD, stroke=LINE, r=14):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" stroke="{stroke}"/>'


def bar(x, y, w, h, fill):
    return f'<rect x="{x:.1f}" y="{y}" width="{w:.1f}" height="{h}" rx="4" fill="{fill}"/>'


def arrow(points):
    return f'<path d="{points}" fill="none" stroke="{ORANGE}" stroke-width="2" marker-end="url(#a)"/>'


def save(name, height, title, desc, parts):
    OUT.mkdir(parents=True, exist_ok=True)
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {height}" role="img" aria-labelledby="t d" '
           f'font-family="Inter, \'Segoe UI\', system-ui, -apple-system, Helvetica, Arial, sans-serif">\n'
           f'<title id="t">{escape(title)}</title>\n<desc id="d">{escape(desc)}</desc>\n'
           f'<defs><marker id="a" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto">'
           f'<path d="M0 0 10 5 0 10z" fill="{ORANGE}"/></marker></defs>\n'
           f'<rect x="1" y="1" width="{W - 2}" height="{height - 2}" rx="20" fill="{BG}" stroke="{LINE}"/>\n'
           + "\n".join(parts) + "\n</svg>\n")
    (OUT / f"{name}.svg").write_text(svg, encoding="utf-8", newline="\n")


def heading(title, sub):
    return [text(36, 50, title, 24, TEXT, 700), text(36, 78, sub, 16, MUTED)]


def pct(v):
    return f"{v * 100:.1f}%"


def pipeline():
    p = heading("From message to verdict", "Every message takes the same path. Nothing is stored on the way.")

    def card(x, y, w, h, step, title, lines):
        out = [box(x, y, w, h), text(x + 18, y + 30, step, 13, ORANGE, 700), text(x + 18, y + 55, title, 18, TEXT, 700)]
        return out + [text(x + 18, y + 84 + i * 24, s, 15, MUTED) for i, s in enumerate(lines)]

    p += card(36, 178, 162, 190, "1  INPUT", "Your message", ["Text or SMS", "Full email (.eml)", "Screenshot", "An open email"])
    p += card(238, 178, 176, 190, "2  CLEAN UP", "Undo tricks", ["FR33 \u2192 FREE", "Hidden letters", "Look-alike letters", "Unwrap links"])
    p += card(454, 108, 212, 152, "3A  LEARNED", "Three AI models", ["Word patterns", "Language transformer", "Extra Trees"])
    p += card(454, 286, 212, 152, "3B  CHECKED", "Rules and facts", ["Every link", "Sender, attachments", "Known scam tactics"])
    p += card(706, 178, 164, 190, "4  WEIGH", "One risk score", ["A combiner weighs", "both sides, then", "checks for a known", "official sender"])
    p += card(910, 178, 154, 190, "5  EXPLAIN", "Your report", ["Risk level", "Category", "Reasons", "What to do"])
    p += [arrow("M198 273H234"), arrow("M414 273H434V184H450"), arrow("M414 273H434V362H450"),
          arrow("M666 184H686V262H702"), arrow("M666 362H686V284H702"), arrow("M870 273H906")]
    save("pipeline", 468, "How SpamFinder checks a message",
         "The message is cleaned up, scored by three models and by rule checks, combined into one risk score, and explained in a report.", p)


def risk_scale():
    p = heading("What the risk score means", "The limits at the normal strictness setting. The strictness slider moves them.")
    x0, w = 36, W - 72
    bands = [(0, .30, SAFE, "Looks safe", "No real warning signs"), (.30, .50, CAUTION, "Be careful", "Something is odd"),
             (.50, .75, SPAM, "Looks like spam", "Unwanted or suspicious"), (.75, 1, DANGER, "Likely a scam", "Don't click, reply or pay")]
    for a, b, colour, name, note in bands:
        x, bw = x0 + a * w, (b - a) * w
        p += [bar(x + 1, 112, bw - 2, 18, colour), text(x + 2, 164, name, 18, TEXT, 700), text(x + 2, 188, note, 14, MUTED),
              text(x + 2, 212, f"{a * 100:.0f}\u2013{b * 100:.0f}%", 14, MUTED)]
    save("risk-scale", 240, "Risk levels", "0 to 30% looks safe, 30 to 50% be careful, 50 to 75% looks like spam, 75% and above likely a scam.", p)


def results():
    s = M["system"]
    (tn, fp), (fn, tp) = s["confusion_matrix"]
    total = tn + fp + fn + tp
    p = heading("Results on messages it had never seen", f"{total:,} test messages: {tn + fp:,} genuine and {fn + tp:,} spam or scam")
    tiles = [("Accuracy", "accuracy", "of all verdicts are right"), ("Precision", "precision", "of flagged messages are really spam"),
             ("Recall", "recall", "of spam and scams are caught"), ("F1 score", "f1", "balance of precision and recall")]
    for i, (name, key, note) in enumerate(tiles):
        x, y = 36 + (i % 2) * 262, 106 + (i // 2) * 146
        p += [box(x, y, 250, 134), text(x + 20, y + 34, name, 16, MUTED, 600), text(x + 20, y + 82, pct(s[key]), 42, TEXT, 700),
              text(x + 20, y + 112, note, 13.5, MUTED)]
    gx, gy, cw, ch = 706, 134, 176, 119
    p += [text(gx + cw / 2, 122, "Called genuine", 15, MUTED, 600, "middle"), text(gx + cw * 1.5 + 6, 122, "Called spam", 15, MUTED, 600, "middle"),
          text(gx - 12, gy + 55, "Really", 15, MUTED, 600, "end"), text(gx - 12, gy + 75, "genuine", 15, MUTED, 600, "end"),
          text(gx - 12, gy + ch + 61, "Really", 15, MUTED, 600, "end"), text(gx - 12, gy + ch + 81, "spam", 15, MUTED, 600, "end")]
    for r, c, n, note, good in [(0, 0, tn, "right", True), (0, 1, fp, "false alarms", False), (1, 0, fn, "missed", False), (1, 1, tp, "caught", True)]:
        x, y = gx + c * (cw + 6), gy + r * (ch + 6)
        p += [box(x, y, cw, ch, "#0f2c26" if good else "#33180f", TEAL if good else ORANGE, 12),
              text(x + cw / 2, y + 60, f"{n:,}", 34, TEXT, 700, "middle"), text(x + cw / 2, y + 88, note, 15, MUTED, 400, "middle")]
    save("results", 412, "Test results", f"Accuracy {pct(s['accuracy'])}, precision {pct(s['precision'])}, recall {pct(s['recall'])}, F1 {pct(s['f1'])}. "
         f"{tn} genuine right, {fp} false alarms, {fn} missed, {tp} caught.", p)


def real_world():
    r = M["real_world"]
    now = {k: r["by_type"][k]["flagged"] for k in BEFORE}
    sizes = [r["by_type"][k]["messages"] for k in BEFORE]
    p = heading("Real scam reports caught, by type", f"Scam texts reported by real people, {min(sizes):,} to {max(sizes):,} per type. None were used in training.")
    x0, w = 270, 760
    p += [f'<circle cx="{x0 + 6}" cy="110" r="6" fill="{GREY}"/>', text(x0 + 20, 115, "Before real-world training", 14, MUTED),
          f'<circle cx="{x0 + 226}" cy="110" r="6" fill="{ORANGE}"/>', text(x0 + 240, 115, "Now", 14, MUTED)]
    bottom = 146 + len(now) * 48
    for t in range(0, 101, 25):
        x = x0 + t / 100 * w
        p += [f'<path d="M{x} 136V{bottom - 8}" stroke="{LINE}"/>', text(x, bottom + 14, f"{t}%", 14, MUTED, 400, "middle")]
    for i, (k, v) in enumerate(now.items()):
        y, a, b = 166 + i * 48, x0 + BEFORE[k] * w, x0 + v * w
        p += [text(x0 - 18, y + 5, NAMES[k], 16, TEXT, 500, "end"), f'<path d="M{a:.1f} {y}H{b:.1f}" stroke="{ORANGE}" stroke-width="2" opacity=".55"/>',
              f'<circle cx="{a:.1f}" cy="{y}" r="7" fill="{GREY}" stroke="{BG}" stroke-width="2"/>', f'<circle cx="{b:.1f}" cy="{y}" r="8" fill="{ORANGE}" stroke="{BG}" stroke-width="2"/>',
              text(f"{a - 14:.1f}", y + 5, f"{BEFORE[k] * 100:.0f}%", 14, MUTED, 400, "end"), text(f"{b + 15:.1f}", y + 5, f"{v * 100:.0f}%", 15, TEXT, 700)]
    save("real-world", bottom + 40, "Real scam reports caught, by type",
         "; ".join(f"{NAMES[k]}: {BEFORE[k] * 100:.0f}% before, {v * 100:.0f}% now" for k, v in now.items()), p)


def dataset():
    names = {"sms": ("Classic SMS", "SMS Spam Collection"), "modern": ("Modern messages", "Written for this project, 7 languages"),
             "real": ("Real-world texts", "Reported scams and everyday texts")}
    d = M["datasets"]
    p = heading("The messages behind it", f"{M['n_messages']:,} in total. {sum(v['test'] for v in d.values()):,} were kept aside for testing; the rest were for training.")
    x0, w = 330, 640
    p += [bar(x0, 100, 14, 14, TEAL), text(x0 + 22, 112, "Genuine", 14, MUTED), bar(x0 + 110, 100, 14, 14, ORANGE), text(x0 + 132, 112, "Spam or scam", 14, MUTED)]
    top = max(v["messages"] for v in d.values())
    for i, (k, (name, note)) in enumerate(names.items()):
        y, n, s = 138 + i * 68, d[k]["messages"], d[k]["spam"]
        g, sw = (n - s) / top * w, s / top * w
        p += [text(36, y + 16, name, 17, TEXT, 700), text(36, y + 37, note, 14, MUTED),
              bar(x0, y, g - 1, 30, TEAL), bar(x0 + g + 1, y, sw - 1, 30, ORANGE),
              text(x0 + 10, y + 20, f"{n - s:,}", 14, "#04110e", 700), text(x0 + g + 10, y + 20, f"{s:,}", 14, "#1a0a03", 700),
              text(f"{x0 + g + sw + 14:.1f}", y + 21, f"{n:,}", 16, TEXT, 700)]
    save("dataset", 356, "Training and test data", "; ".join(f"{names[k][0]}: {v['messages']} messages, {v['spam']} spam" for k, v in d.items()), p)


if __name__ == "__main__":
    for draw in (pipeline, risk_scale, results, real_world, dataset):
        draw()
    print("Saved", ", ".join(sorted(f.name for f in OUT.glob("*.svg"))))
