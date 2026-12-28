"""Check local documentation links, artwork and the packaged skill entry point."""
from pathlib import Path
import re
import sys
from urllib.parse import unquote, urlsplit

root = Path(__file__).resolve().parents[1]
skill = root / "SKILL.md"
documents = [*root.glob("README*.md"), skill, root / ".github/CONTRIBUTING.md"]
errors = []
checked = 0
for doc in documents:
    text = doc.read_text(encoding="utf-8")
    if doc == skill:
        header = text.split("---", 2)
        if len(header) != 3 or "name: bio-idea" not in header[1].splitlines():
            errors.append(f"Unexpected skill name in {doc.name}")
    text = re.sub(r"(?ms)^```.*?^```[ \t]*$", "", text)
    targets = re.findall(r"\]\(([^()\s]+)\)", text)
    targets += re.findall(r'\b(?:src|srcset|href)="([^"]+)"', text)
    for target in targets:
        url = urlsplit(target)
        if url.scheme or url.netloc or not url.path:
            continue
        path = (doc.parent / unquote(url.path)).resolve()
        checked += 1
        if root not in (path, *path.parents) or not path.exists():
            errors.append(f"{doc.relative_to(root)} -> {target}")
if errors:
    sys.exit("\n".join(errors))
print(f"{len(documents)} documents and {checked} local links checked.")
