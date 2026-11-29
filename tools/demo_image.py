"""Draws assets/demo.svg and assets/demo-dark.svg: the SaaS example, before and after.

    python tools/demo_image.py

Every line in the drawing is what
`antihallucination verify examples/saas/written_by_an_ai.txt --data examples/saas/data.json`
prints; tests/test_tools.py holds the drawing to it.
"""

from pathlib import Path
from xml.sax.saxutils import escape

ASSETS = Path(__file__).resolve().parents[1] / "assets"

LIGHT = {
    "fg": "#1f2328", "muted": "#59636e", "accent": "#0969da",
    "box_fill": "#f6f8fa", "box_stroke": "#d1d9e0", "out_fill": "#ddf4ff",
    "rule": "#d1d9e0", "ok": "#1a7f37", "warn": "#9a6700", "bad": "#d1242f",
}
DARK = {
    "fg": "#f0f6fc", "muted": "#9198a1", "accent": "#4493f8",
    "box_fill": "#151b23", "box_stroke": "#3d444d", "out_fill": "#0c2d6b",
    "rule": "#3d444d", "ok": "#3fb950", "warn": "#d29922", "bad": "#f85149",
}

W, H = 980, 600
TITLE = "Anti-Hallucination on a real AI answer"
DESC = (
    "What the AI wrote: In October 2026, MRR grew 8% to $49,000 thanks to the new pricing page. "
    "Churn fell to 2.3%. We added 37 new customers, and growth will continue next month. "
    "Your data: MRR 48,200 USD, MRR change +6.1%, churn 2.3%, churn change -0.4 points, 37 new customers. "
    "verify() checks each sentence with no model: the first sentence is replaced because 8% and 49,000 are not "
    "in your data and 'thanks to' states a cause the data does not record; 'Churn fell to 2.3%.' is kept; the "
    "last sentence is replaced because 'growth' claims a move no data backs and 'will' and 'next month' forecast. "
    "What goes out: MRR was 48,200 USD (+6.1%). Churn fell to 2.3%. 37 new customers joined. Plus a receipt "
    "that replay() reruns."
)


def t(x: int, y: int, cls: str, content: str, anchor: str | None = None) -> str:
    a = f' text-anchor="{anchor}"' if anchor else ""
    return f'  <text class="{cls}" x="{x}" y="{y}"{a}>{content}</text>'


def span(text: str, cls: str | None = None) -> str:
    text = escape(text)
    return f'<tspan class="{cls}">{text}</tspan>' if cls else text


def build(p: dict[str, str], other: str) -> str:
    css = f"""
    .sans {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", "Noto Sans", Helvetica, Arial, sans-serif; }}
    .mono {{ font-family: ui-monospace, SFMono-Regular, "SF Mono", Menlo, Consolas, "Liberation Mono", monospace; }}
    .fg {{ fill: {p['fg']}; }}
    .muted {{ fill: {p['muted']}; }}
    .accent {{ fill: {p['accent']}; }}
    .ok {{ fill: {p['ok']}; }}
    .warn {{ fill: {p['warn']}; }}
    .bad {{ fill: {p['bad']}; font-weight: 600; text-decoration: underline; }}
    .x {{ fill: {p['bad']}; font-weight: 700; }}
    .h {{ font-size: 15px; font-weight: 600; }}
    .big {{ font-size: 14.5px; }}
    .b {{ font-size: 13.5px; }}
    .m {{ font-size: 12.5px; }}
    .mark {{ font-size: 13px; font-weight: 700; }}
    .strong {{ font-weight: 600; }}
    .box {{ fill: {p['box_fill']}; stroke: {p['box_stroke']}; stroke-width: 1; }}
    .out {{ fill: {p['out_fill']}; stroke: {p['accent']}; stroke-width: 2; }}
    .rule {{ stroke: {p['rule']}; stroke-width: 1; }}
  """
    o = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-labelledby="title desc">',
        f'  <title id="title">{escape(TITLE)}</title>',
        f'  <desc id="desc">{escape(DESC)}</desc>',
        f"  <!-- Same drawing as {other}; only the palette in <style> differs. -->",
        f"  <style>{css}</style>",
    ]

    # What the AI wrote
    o.append('  <rect class="box" x="10" y="10" width="596" height="150" rx="10"/>')
    o.append(t(26, 38, "sans fg h", "What the AI wrote"))
    o.append(t(26, 72, "sans fg big", span("In October 2026, MRR grew ") + span("8%", "bad") + span(" to ")
               + span("$49,000", "bad") + span(" ") + span("thanks to the new", "bad")))
    o.append(t(26, 96, "sans fg big", span("pricing page", "bad") + span(". Churn fell to 2.3%. We added 37 new customers,")))
    o.append(t(26, 120, "sans fg big", span("and ") + span("growth will continue next month", "bad") + span(".")))
    o.append(t(26, 146, "sans muted m", "Reads fine. Two figures, a cause, a trend and a forecast are not in the data."))

    # Your data
    o.append('  <rect class="box" x="622" y="10" width="348" height="150" rx="10"/>')
    o.append(t(638, 38, "sans fg h", "Your data"))
    rows = [("mrr", "48,200 USD"), ("mrr_change", "+6.1%"), ("churn", "2.3%"),
            ("churn_change", "-0.4 pp"), ("new_customers", "37")]
    for i, (name, value) in enumerate(rows):
        y = 66 + i * 20
        o.append(t(638, y, "mono muted m", name))
        o.append(t(954, y, "mono accent m", escape(value), anchor="end"))

    # The checks
    o.append(t(26, 190, "sans muted b", span("verify()", "accent") + span(" checks each sentence against your data. No model, no API call.")))
    o.append('  <rect class="box" x="10" y="202" width="960" height="282" rx="10"/>')
    x_mark, x_text = 26, 128

    def finding(y: int, text: str) -> str:
        return t(x_text, y, "mono muted m", span("✗ ", "x") + escape(text))

    o.append(t(x_mark, 230, "mono warn mark", "↺ replaced"))
    o.append(t(x_text, 230, "sans fg b", "In October 2026, MRR grew 8% to $49,000 thanks to the new pricing page."))
    o.append(finding(252, "«8%» is not in your facts, labels or sources"))
    o.append(finding(272, "«49,000» is not in your facts, labels or sources"))
    o.append(finding(292, "«thanks to» states a cause your data does not record"))
    o.append(t(x_text, 314, "mono m", span("→ ", "accent") + span("MRR was 48,200 USD (+6.1%).", "fg")))
    o.append('  <line class="rule" x1="26" y1="330" x2="954" y2="330"/>')
    o.append(t(x_mark, 356, "mono ok mark", "✓ kept"))
    o.append(t(x_text, 356, "sans fg b", "Churn fell to 2.3%."))
    o.append('  <line class="rule" x1="26" y1="372" x2="954" y2="372"/>')
    o.append(t(x_mark, 398, "mono warn mark", "↺ replaced"))
    o.append(t(x_text, 398, "sans fg b", "We added 37 new customers, and growth will continue next month."))
    o.append(finding(420, "«growth» claims a move that no change fact or source backs"))
    o.append(finding(440, "«will», «next month» forecast; the text may only describe the data"))
    o.append(t(x_text, 462, "mono m", span("→ ", "accent") + span("37 new customers joined.", "fg")))

    # What goes out
    o.append('  <rect class="out" x="10" y="500" width="960" height="90" rx="10"/>')
    o.append(t(26, 528, "sans fg h", "What goes out"))
    o.append(t(26, 556, "sans fg big strong", "MRR was 48,200 USD (+6.1%). Churn fell to 2.3%. 37 new customers joined."))
    o.append(t(26, 578, "mono muted m", "+ receipt sha256:3369136642c5…  replay() reruns it and gets the same decisions"))
    o.append("</svg>")
    return "\n".join(o) + "\n"


def main() -> None:
    (ASSETS / "demo.svg").write_text(build(LIGHT, "demo-dark.svg"), encoding="utf-8", newline="\n")
    (ASSETS / "demo-dark.svg").write_text(build(DARK, "demo.svg"), encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
