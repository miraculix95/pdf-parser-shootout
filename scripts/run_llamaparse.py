"""Run LlamaParse Agentic on a PDF and write per-page Markdown.

Requires:
  pip install llama-cloud-services
  export LLAMA_CLOUD_API_KEY=llx-...

Usage:
  python3 scripts/run_llamaparse.py input.pdf [output.md]
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

from llama_cloud_services import LlamaParse


def main() -> int:
    if len(sys.argv) < 2:
        print(__doc__)
        return 2
    src = Path(sys.argv[1])
    out = Path(sys.argv[2]) if len(sys.argv) >= 3 else Path("outputs/llamaparse/full.md")

    api_key = os.environ.get("LLAMA_CLOUD_API_KEY")
    if not api_key:
        print("error: set LLAMA_CLOUD_API_KEY in env", file=sys.stderr)
        return 1

    # EU keys must hit the EU endpoint. Comment out / change for US accounts.
    base_url = os.environ.get(
        "LLAMA_CLOUD_BASE_URL",
        "https://api.cloud.eu.llamaindex.ai",
    )

    parser = LlamaParse(
        api_key=api_key,
        base_url=base_url,
        result_type="markdown",
        parse_mode="parse_page_with_agent",
        verbose=True,
    )

    result = parser.parse(str(src))
    pages = result.pages
    print(f"parsed {len(pages)} page(s)")

    out.parent.mkdir(parents=True, exist_ok=True)
    md = "\n".join(
        f"<!-- ==== PAGE {i+1} ==== -->\n\n{page.md}\n" for i, page in enumerate(pages)
    )
    out.write_text(md)
    print(f"wrote {out} ({out.stat().st_size // 1024} KB)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
