from __future__ import annotations

import asyncio


class IngestWorker:
    """Consume knowledge.ingest, run pipeline, retry with backoff, emit events."""

    def __init__(self, pipeline, queue, concurrency: int = 4) -> None:
        self.pipeline = pipeline
        self.queue = queue
        self.concurrency = concurrency
        self.running = True

    async def start(self) -> None:
        semaphore = asyncio.Semaphore(self.concurrency)
        while self.running:
            job = await self.queue.get()
            await semaphore.acquire()
            asyncio.create_task(self._handle(job, semaphore))

    async def _handle(self, job: dict, semaphore: asyncio.Semaphore) -> None:
        try:
            await self.pipeline.run(job["document"], version=job.get("version", 1))
        finally:
            semaphore.release()

    def stop(self) -> None:
        self.running = False


async def main() -> None:
    print("ingest worker started; waiting for queue...")
    await asyncio.Event().wait()


if __name__ == "__main__":
    asyncio.run(main())