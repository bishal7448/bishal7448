"""Write a dark version of each card in metrics/ using GitHub's dark palette."""
import re
from pathlib import Path

DARK = {
    "#ebedf0": "#161b22", "#9be9a8": "#0e4429", "#40c463": "#006d32",
    "#30a14e": "#26a641", "#216e39": "#39d353",
    "#0366d6": "#4493f8", "#777777": "#9198a1", "#777": "#9198a1", "#959da5": "#9198a1",
}
PATTERN = re.compile("(" + "|".join(sorted(DARK, key=len, reverse=True)) + r")\b", re.I)


def add_viewbox(svg):
    """Without a viewBox some browsers crop a resized card instead of scaling it."""
    root = re.search(r"<svg[^>]*>", svg).group()
    size = re.search(r'width="(\d+)" height="(\d+)"', root)
    if "viewBox" in root or not size:
        return svg
    return svg.replace(root, root[:-1] + f' viewBox="0 0 {size[1]} {size[2]}">', 1)


for name in ("calendar", "isocalendar", "languages"):
    card = Path("metrics", name + ".svg")
    if not card.exists():
        continue
    svg = add_viewbox(card.read_text(encoding="utf-8"))
    card.write_text(svg, encoding="utf-8", newline="\n")
    dark = PATTERN.sub(lambda match: DARK[match[1].lower()], svg)
    card.with_name(name + "-dark.svg").write_text(dark, encoding="utf-8", newline="\n")
