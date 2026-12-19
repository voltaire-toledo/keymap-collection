"""Render the illustrated firmware guides with Pandoc 3. Run after editing docs/flash/*.md."""
from pathlib import Path
import subprocess

folder = Path(__file__).resolve().parents[1] / "docs/flash"
for slug, board in [("b1-pro", "b1pro"), ("v1-max", "v1max")]:
    source = folder / f"{slug}.md"
    title = source.read_text(encoding="utf8").splitlines()[0][2:]
    body = subprocess.check_output(
        ["pandoc", "-f", "gfm", "-t", "html5", "--wrap=none", "--syntax-highlighting=none", str(source)],
        encoding="utf8",
    )
    (folder / f"{slug}.html").write_text(f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{title}</title>
  <link rel="stylesheet" href="guide.css">
</head>
<body>
  <nav><a href="../index.html#{board}">&larr; Back to keymaps</a></nav>
  <main>
{body}
  </main>
</body>
</html>
""", encoding="utf8")
