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


def markdown_files():
    # Stay out of local work/, virtual environments and external checkouts.
    docs = list(ROOT.glob("*.md"))
    for folder in ("Roadmap", "audio", "benchmarks", "capture", "data", "docs", "lab",
                   "pilot", "research", "tests", "tools", "virt"):
        docs.extend((ROOT / folder).rglob("*.md"))
    return sorted(docs)


def main():
    errors = []
    count = 0
    docs = markdown_files()
    links = {doc: set() for doc in docs}
    for doc in docs:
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
            else:
                page = target / "README.md" if target.is_dir() else target
                if page in links:
                    links[doc].add(page)

    # Working links alone cannot tell us whether a newcomer can find a guide.
    pending = [ROOT / "README.md"]
    reached = set()
    while pending:
        page = pending.pop()
        if page not in reached:
            reached.add(page)
            pending.extend(links.get(page, ()))
    for doc in sorted(set(docs) - reached):
        errors.append(f"{doc.relative_to(ROOT)} is unreachable from README.md")
    if errors:
        raise SystemExit("\n".join(errors))
    print(f"{count} local links and section references checked in {len(docs)} reachable Markdown files.")


if __name__ == "__main__":
    main()
