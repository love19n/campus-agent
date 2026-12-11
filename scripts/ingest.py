from __future__ import annotations

import argparse
import json
from pathlib import Path


def main() -> None:
    parser = argparse.ArgumentParser(description="Ingest knowledge base demo")
    parser.add_argument("--input", default="data/knowledge_base.jsonl")
    parser.add_argument("--output", default="outputs/ingest_report.json")
    args = parser.parse_args()

    documents = [json.loads(line) for line in Path(args.input).read_text(encoding="utf-8").splitlines() if line.strip()]
    chunks = sum(max(1, len(document["content"]) // 300) for document in documents)
    report = {
        "documents": len(documents),
        "chunks": chunks,
        "namespaces": sorted({document.get("category", "general") for document in documents}),
        "status": "indexed",
    }
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()