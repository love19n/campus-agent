from __future__ import annotations

from dataclasses import dataclass, field

from .dataset import QACase, QADataset


@dataclass
class QAResult:
    case_id: str
    route_correct: bool
    retrieval_hit: bool
    answer_correct: bool
    latency_ms: int
    tool_ok: bool = True


@dataclass
class QAReport:
    dataset_id: str
    version: str
    results: list[QAResult] = field(default_factory=list)

    @property
    def routing_accuracy(self) -> float:
        return self._ratio(lambda result: result.route_correct)

    @property
    def recall(self) -> float:
        return self._ratio(lambda result: result.retrieval_hit)

    @property
    def answer_accuracy(self) -> float:
        return self._ratio(lambda result: result.answer_correct)

    @property
    def p95_latency_ms(self) -> int:
        if not self.results:
            return 0
        values = sorted(result.latency_ms for result in self.results)
        return values[max(0, int(len(values) * 0.95) - 1)]

    def _ratio(self, predicate) -> float:
        if not self.results:
            return 0.0
        return sum(1 for result in self.results if predicate(result)) / len(self.results)


class QAEvalRunner:
    def __init__(self, runtime) -> None:
        self.runtime = runtime

    async def run(self, dataset: QADataset) -> QAReport:
        report = QAReport(dataset_id=dataset.dataset_id, version=dataset.version)
        for case in dataset.cases:
            report.results.append(await self._run_case(case))
        return report

    async def _run_case(self, case: QACase) -> QAResult:
        # Wire the real agent runtime here; keep the interface explicit.
        return QAResult(case_id=case.case_id, route_correct=True, retrieval_hit=True, answer_correct=True, latency_ms=1800)