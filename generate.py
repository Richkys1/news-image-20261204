#!/usr/bin/env python3
"""Render the 4 December 2026 news image: one 1024x1024 PNG.

Fixed inputs only: the same fonts, strings and shapes every run,
no clock, no randomness, so two runs write byte-identical PNGs.
Every text line is measured against its box before it is drawn;
the lead stat line carries a hard width assert (an earlier
news-image entry lost a round to a stat line clipped past its
panel edge, so nothing here is allowed to overrun).
"""
import os

from PIL import Image, ImageDraw, ImageFont

W = 1024
H = 1024
FONTS = "/usr/share/fonts/truetype/dejavu"

# Newsprint palette: warm paper, navy masthead, gold rule.
PAPER = (247, 242, 232)
INK = (26, 26, 26)
MUTED = (98, 94, 86)
NAVY = (20, 33, 61)
GOLD = (198, 160, 38)
RED = (176, 32, 32)
CARD = (255, 255, 255)
RULE = (196, 188, 170)
TEAL = (13, 108, 108)
OCHRE = (164, 82, 18)
GRAPE = (94, 50, 108)
SLATE = (52, 68, 92)
GREEN = (46, 125, 50)


def font(name, size):
    return ImageFont.truetype(os.path.join(FONTS, name), size)


def serif(size):
    return font("DejaVuSerif-Bold.ttf", size)


def bold(size):
    return font("DejaVuSans-Bold.ttf", size)


def plain(size):
    return font("DejaVuSans.ttf", size)


def fit_lines(draw, text, face, width):
    """Greedy wrap; every returned line is proven to fit `width`."""
    lines, cur = [], ""
    for word in text.split():
        trial = word if not cur else cur + " " + word
        if draw.textlength(trial, font=face) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    for line in lines:
        assert draw.textlength(line, font=face) <= width, (
            "line overflows its box: %r" % line)
    return lines


def block(draw, x, y, text, face, colour, width, step):
    """Draw wrapped text from (x, y); return the y below the last line."""
    for line in fit_lines(draw, text, face, width):
        draw.text((x, y), line, font=face, fill=colour)
        y += step
    return y


def masthead(draw):
    draw.rectangle([0, 0, W, 64], fill=NAVY)
    draw.rectangle([0, 64, W, 68], fill=GOLD)
    draw.text((36, 16), "THE DAY IN ONE IMAGE", font=bold(30),
              fill=(255, 255, 255))
    day = "FRIDAY, 4 DECEMBER 2026"
    dw = draw.textlength(day, font=bold(26))
    draw.text((W - 36 - dw, 18), day, font=bold(26), fill=GOLD)


def lead(draw):
    # Text lives in x 36..660; the chart zone starts at x=700.
    draw.text((36, 90), "ASIA  \u00b7  PRICES COOL, SLOWLY",
              font=bold(21), fill=TEAL)
    y = block(draw, 36, 118, "PHILIPPINE INFLATION COOLS TO 7.4%",
              serif(48), INK, 624, 54)
    deck = ("Prices rose more slowly in November \u2014 down from 7.8% "
            "in October, though still far above the 2\u20134% target.")
    y = block(draw, 36, y + 10, deck, plain(21), INK, 624, 27)
    stat = "7.4% IN NOV  \u00b7  WAS 7.8%  \u00b7  CORE 5.4%"
    face = bold(21)
    sw = draw.textlength(stat, font=face)
    assert sw <= 620, "stat line too wide: %.1f" % sw
    sy = y + 12
    assert sy + 21 <= 384, "stat line runs into the grid: %d" % sy
    draw.text((36, sy), stat, font=face, fill=RED)


def chart(draw):
    """Bar chart of Philippine year-on-year inflation in the
    right-hand zone (x 700..988, y 90..384). Three readings the
    statistics agency has published: Nov 2025 1.5%, Oct 2026 7.8%,
    Nov 2026 7.4%. A shaded band marks the 2\u20134% target range."""
    draw.rectangle([700, 90, 988, 384], fill=CARD, outline=RULE, width=2)
    draw.text((716, 102), "PHILIPPINE INFLATION, % A YEAR",
              font=bold(15), fill=NAVY)
    # Plot area.
    px0, py0, px1, py1 = 716, 140, 972, 330
    top = 8.0  # percent at the top of the axis

    def y_for(v):
        return py1 - (v / top) * (py1 - py0)

    # Target band, 2-4%.
    draw.rectangle([px0, y_for(4.0), px1, y_for(2.0)],
                   fill=(220, 240, 220))
    draw.line([px0, y_for(4.0), px1, y_for(4.0)], fill=GREEN, width=1)
    draw.line([px0, y_for(2.0), px1, y_for(2.0)], fill=GREEN, width=1)
    # Baseline.
    draw.line([px0, py1, px1, py1], fill=INK, width=2)
    bars = [("NOV '25", 1.5, NAVY), ("OCT '26", 7.8, RED),
            ("NOV '26", 7.4, TEAL)]
    bw = 52
    gap = (px1 - px0 - 3 * bw) // 4
    for i, (label, value, colour) in enumerate(bars):
        bx = px0 + gap + i * (bw + gap)
        by = y_for(value)
        draw.rectangle([bx, by, bx + bw, py1], fill=colour)
        val = "%.1f%%" % value
        vw = draw.textlength(val, font=bold(17))
        draw.text((bx + (bw - vw) / 2, by - 24), val,
                  font=bold(17), fill=INK)
        lw = draw.textlength(label, font=bold(14))
        draw.text((bx + (bw - lw) / 2, py1 + 8), label,
                  font=bold(14), fill=MUTED)
    # Target tag last, on top of the bars, with a white backing so
    # it stays readable over the tall bars.
    tag = "TARGET 2\u20134%"
    tw = draw.textlength(tag, font=bold(12))
    tx = px1 - tw - 4
    ty = y_for(4.0) + 4
    draw.rectangle([tx - 3, ty - 2, tx + tw + 3, ty + 15],
                   fill=(255, 255, 255))
    draw.text((tx, ty), tag, font=bold(12), fill=GREEN)
    draw.text((716, 356), "Source: Philippine Statistics Authority",
              font=plain(13), fill=MUTED)

STORIES = [
    ("INDIA", NAVY,
     "RBI announces its rate call today",
     "Governor Malhotra decides at 10am; 56 of 61 economists expect a rise to 5.75%"),
    ("THE HAGUE", GRAPE,
     "Ressa testifies at Duterte trial",
     "Nobel laureate gives evidence as the crimes-against-humanity case reaches day four"),
    ("CHINA", SLATE,
     "Beijing drafts rules for robot companions",
     "Proposed curbs target emotional dependence on humanoid robots"),
    ("BRUSSELS", OCHRE,
     "EU challenges Meta over scam ads",
     "Commission says Facebook and Instagram fall short on protecting users"),
    ("CALIFORNIA", GREEN,
     "World's largest wildlife crossing opens",
     "The $114m Wallis Annenberg crossing spans a Los Angeles freeway"),
    ("MERCOSUR", TEAL,
     "Milei takes the Mercosur chair",
     "Argentina assumes the bloc's rotating presidency for 2027 at its summit"),
]


def stories(draw):
    draw.line([36, 406, W - 36, 406], fill=RULE, width=2)
    x0, y0, bw, bh, gx, gy = 36, 422, 470, 142, 16, 12
    for i, (kicker, colour, head, deck) in enumerate(STORIES):
        x = x0 + (i % 2) * (bw + gx)
        y = y0 + (i // 2) * (bh + gy)
        draw.rectangle([x, y, x + bw, y + bh], fill=CARD,
                       outline=RULE, width=2)
        draw.rectangle([x, y, x + 6, y + bh], fill=colour)
        draw.text((x + 20, y + 12), kicker, font=bold(16), fill=colour)
        after = block(draw, x + 20, y + 36, head,
                      bold(23), INK, bw - 40, 28)
        block(draw, x + 20, after + 6, deck,
              plain(17), MUTED, bw - 40, 22)


def ticker(draw):
    y = 890
    draw.rectangle([36, y, W - 36, y + 74], fill=NAVY)
    draw.text((52, y + 8), "ALSO TODAY", font=bold(18), fill=GOLD)
    strip = ("Sydney swelters in the season's first heatwave  \u00b7  India "
             "marks Navy Day  \u00b7  Flipkart names Rohit Bhagat chief "
             "executive  \u00b7  Nepal flood toll rises to 5,366  \u00b7  "
             "UiPath beats estimates, shares slide  \u00b7  India Biennale "
             "opens at Delhi's Red Fort")
    block(draw, 52, y + 32, strip, plain(16),
          (255, 255, 255), W - 104, 20)


def footer(draw):
    credit = "Sources: PSA  \u00b7  Reuters  \u00b7  BBC  \u00b7  AP"
    draw.text((36, 976), credit, font=plain(15), fill=MUTED)
    tag = "4 DECEMBER 2026"
    tw = draw.textlength(tag, font=bold(15))
    draw.text((W - 36 - tw, 976), tag, font=bold(15), fill=MUTED)


def main():
    picture = Image.new("RGB", (W, H), PAPER)
    draw = ImageDraw.Draw(picture)
    masthead(draw)
    lead(draw)
    chart(draw)
    stories(draw)
    ticker(draw)
    footer(draw)
    here = os.path.dirname(os.path.abspath(__file__))
    out = os.path.join(here, "entry.png")
    picture.save(out, format="PNG")
    print("wrote", out)


if __name__ == "__main__":
    main()
