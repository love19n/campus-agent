from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path


@dataclass
class QACase:
    case_id: str
    question: str
    expected_route: str
    gold_doc_ids: list[str] = field(default_factory=list)
    gold_answer: str = ""
    tags: list[str] = field(default_factory=list)


@dataclass
class QADataset:
    dataset_id: str
    version: str
    cases: list[QACase]

    @classmethod
    def load(cls, path: str | Path, dataset_id: str, version: str = "v1") -> "QADataset":
        cases: list[QACase] = []
        with open(path, "r", encoding="utf-8") as handle:
            for line in handle:
                if not line.strip():
                    continue
                row = json.loads(line)
                cases.append(
                    QACase(
                        case_id=row.get("case_id", f"case-{len(cases) + 1}"),
                        question=row["question"],
                        expected_route=row.get("expected_route", "general"),
                        gold_doc_ids=row.get("gold_doc_ids", []),
                        gold_answer=row.get("gold_answer", ""),
                        tags=row.get("tags", []),
                    )
                )
        return cls(dataset_id=dataset_id, version=version, cases=cases)