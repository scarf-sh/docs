"""Make the externally hosted API reference discoverable in site search."""

import json
from pathlib import Path

from mkdocs.plugins import event_priority


@event_priority(-100)
def on_post_build(config):
    # Run after the search plugin writes its index. Use the navigation URL as the
    # source of truth so the search result links directly to the same reference.
    api_url = next(item["API Docs"] for item in config["nav"] if "API Docs" in item)
    index_path = Path(config["site_dir"]) / "search" / "search_index.json"
    index = json.loads(index_path.read_text(encoding="utf-8"))
    index["docs"].append({
        "location": api_url,
        "title": "API Docs",
        "text": "Scarf API reference and REST API documentation, including v2 and v3 endpoints.",
    })
    index_path.write_text(json.dumps(index), encoding="utf-8")
