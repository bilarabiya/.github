import subprocess
import sys
from pathlib import Path

from shapes import COLORS, Word, page, star

NAMES = {
    "naskh": "نسخ",
    "dabt": "ضبط",
    "kashf": "كشف",
    "yusr": "يُسر",
    "imla": "إملاء",
    "siyaq": "سياق",
    "qiyas": "قياس",
    "qatf": "قطف",
    "st-arabic": "الطرفية",
    "dmenu-arabic": "القائمة",
    "poppler-arabic": "القارئ",
    "arabic-terminal-tests": "الاختبارات",
    "irab": "إعراب",
    "arabic-reference": "المرجع",
    ".github": "بالعربية",
}
WIDTH = 880
SIZE = 256
EDGE = 20
GAP = 44


def header(text, colors):
    word = Word(text, SIZE)
    if word.width > WIDTH - 2 * EDGE:
        raise ValueError(f"{text} is wider than the picture")
    baseline = EDGE - word.top
    line = baseline + word.bottom + GAP + 20
    middle = WIDTH / 2
    gold = colors["gold"]
    body = word.draw(middle - word.width / 2, baseline, colors["ink"])
    body += (
        f'<path d="M{EDGE + 10} {line:.2f}H{middle - 52}M{middle + 52} {line:.2f}H{WIDTH - EDGE - 10}" '
        f'stroke="{gold}" stroke-width="3"/>'
    )
    for side in (-38, 38):
        body += f'<circle cx="{middle + side}" cy="{line:.2f}" r="3.2" fill="{gold}"/>'
    body += star(middle, line, 14, 2.8, gold)
    return page(WIDTH, round(line + 20 + EDGE), body, text)


out = Path(sys.argv[1])
for name in sys.argv[2:] or NAMES:
    folder = out / name
    folder.mkdir(parents=True, exist_ok=True)
    for mode, colors in COLORS.items():
        subprocess.run(
            ["rsvg-convert", "-o", str(folder / f"header-{mode}.png")],
            input=header(NAMES[name], colors).encode(),
            check=True,
        )
