import base64
import json
import os
import re
import sys
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from shapes import COLORS, Word, page, star

PROJECTS = json.loads(Path(__file__).with_name("projects.json").read_text())
OUT = Path(__file__).parent.parent / "badges"
HEIGHT = 32
SIZE = 19
SIDE = 12
ROOM = 24
BASELINE = 20.5


def badge(label, value, colors):
    right, left = Word(label, SIZE), Word(value, SIZE)
    width = round(2 * SIDE + left.width + ROOM + right.width)
    middle = SIDE + left.width + ROOM / 2
    body = (
        f'<rect x=".5" y=".5" width="{width - 1}" height="{HEIGHT - 1}" fill="none" '
        f'stroke="{colors["gold"]}"/>'
    )
    body += left.draw(SIDE, BASELINE, colors["gold"])
    body += star(middle, HEIGHT / 2, 3, 0.9, colors["gold"])
    body += right.draw(width - SIDE - right.width, BASELINE, colors["ink"])
    return page(width, HEIGHT, body, f"{label}: {value}")


def ask(path):
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "badges"}
    if os.environ.get("GH_TOKEN"):
        headers["Authorization"] = "Bearer " + os.environ["GH_TOKEN"]
    request = urllib.request.Request("https://api.github.com/repos/bilarabiya/" + path, headers=headers)
    with urllib.request.urlopen(request, timeout=30) as answer:
        return json.load(answer)


def version(name, project):
    if "version" in project:
        file = ask(f"{name}/contents/{project['version']}")
        text = base64.b64decode(file["content"]).decode()
        return re.search(r'VERSION = "([^"]+)"', text)[1]
    return ask(f"{name}/releases/latest")["tag_name"].removeprefix("v")


def tests(name, project):
    runs = ask(
        f"{name}/actions/workflows/test.yml/runs?branch={project['branch']}&status=completed&per_page=20"
    )["workflow_runs"]
    results = [run["conclusion"] for run in runs if run["event"] != "pull_request"]
    result = next(result for result in results if result in ("success", "failure", "timed_out"))
    return "ناجحة" if result == "success" else "فاشلة"


def write(name, kind, label, value):
    for mode, colors in COLORS.items():
        file = OUT / name / f"{kind}-{mode}.svg"
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text(badge(label, value, colors))
    print(name, kind, value)


def find(job):
    name, kind, label, search = job
    try:
        return name, kind, label, search(name, PROJECTS[name])
    except (OSError, KeyError, StopIteration, TypeError) as error:
        print(f"{name} {kind} kept as it was: {error!r}", file=sys.stderr)
        return name, kind, label, None


def main():
    jobs = []
    for name, project in PROJECTS.items():
        write(name, "license", "الرخصة", project["license"])
        if "aur" in project:
            write(name, "aur", "AUR", project["aur"])
        if "page" in project:
            write(name, "page", "الشرح", "في الموقع")
        jobs.append((name, "tests", "الاختبارات", tests))
        if project.get("version", True):
            jobs.append((name, "version", "الإصدار", version))
    with ThreadPoolExecutor(8) as pool:
        found = list(pool.map(find, jobs))
    for name, kind, label, value in found:
        if value:
            write(name, kind, label, value)
    return any(value is None for *_, value in found)


if __name__ == "__main__":
    sys.exit(main())
