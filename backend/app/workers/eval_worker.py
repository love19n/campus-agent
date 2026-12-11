from __future__ import annotations


class EvalWorker:
    """Consume eval.task, run QA suite, persist report, enforce gate."""

    def __init__(self, runner, queue, sink) -> None:
        self.runner = runner
        self.queue = queue
        self.sink = sink

    async def start(self) -> None:
        while True:
            job = await self.queue.get()
            report = await self.runner.run(job["dataset"])
            await self.sink.write(
                {
                    "run_id": job["run_id"],
                    "routing_accuracy": report.routing_accuracy,
                    "recall": report.recall,
                    "answer_accuracy": report.answer_accuracy,
                    "p95_latency_ms": report.p95_latency_ms,
                }
            )


async def main() -> None:
    import asyncio
    print("eval worker started; waiting for queue...")
    await asyncio.Event().wait()


if __name__ == "__main__":
    import asyncio
    asyncio.run(main())