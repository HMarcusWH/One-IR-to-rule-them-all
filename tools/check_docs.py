"""Check relative links in repository Markdown, including section references, without a network."""
from pathlib import Path
import re
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
LINK = re.compile(r"!?\[[^\]\n]*\]\(([^ )\n]+)")
HEADING = re.compile(r"^#{1,6}\s+(.+)$", re.M)


def slugs(path):
    text = path.read_text(encoding="utf-8")
    return {re.sub(r"[^\w -]", "", h.lower()).replace(" ", "-") for h in HEADING.findall(text)}


def main():
    errors = []
    count = 0
    # Stay out of local work/, virtual environments and external checkouts.
    docs = list(ROOT.glob("*.md"))
    for folder in ("Roadmap", "audio", "benchmarks", "capture", "docs", "lab",
                   "pilot", "research", "tests", "tools", "virt"):
        docs.extend((ROOT / folder).rglob("*.md"))
    for doc in sorted(docs):
        for dest in LINK.findall(doc.read_text(encoding="utf-8")):
            url = urlsplit(dest)
            if url.scheme in ("https", "http"):
                continue
            target = (doc.parent/unquote(url.path)).resolve() if url.path else doc
            count += 1
            if not target.is_relative_to(ROOT) or not target.exists():
                errors.append(f"{doc.relative_to(ROOT)} links to missing {dest}")
            elif url.fragment and target.suffix == ".md" and unquote(url.fragment) not in slugs(target):
                errors.append(f"{doc.relative_to(ROOT)} links to missing section {dest}")
    if errors:
        raise SystemExit("\n".join(errors))
    print(f"{count} local links and section references checked in {len(docs)} Markdown files.")


if __name__ == "__main__":
    main()
