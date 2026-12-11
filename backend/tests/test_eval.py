from __future__ import annotations

from app.evaluation.dataset import QADataset


def test_qa_dataset_loads() -> None:
    dataset = QADataset.load("eval/datasets/qa_200.jsonl", dataset_id="qa_200", version="v4")
    assert len(dataset.cases) == 5
    assert dataset.cases[0].expected_route == "admissions"
    assert dataset.cases[0].gold_doc_ids