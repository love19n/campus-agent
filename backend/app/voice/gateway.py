from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum


class DigitalHumanState(str, Enum):
    IDLE = "idle"
    LISTENING = "listening"
    THINKING = "thinking"
    SPEAKING = "speaking"
    INTERRUPTED = "interrupted"


@dataclass
class VoiceSession:
    session_id: str
    tenant_id: str
    state: DigitalHumanState = DigitalHumanState.IDLE
    asr_partial: str = ""
    tts_queue: list[str] = field(default_factory=list)


class ASRProvider:
    async def stream(self, audio_chunk: bytes) -> str:
        raise NotImplementedError("wire ASR streaming here")


class TTSProvider:
    async def synthesize(self, text: str, voice: str = "female-1") -> bytes:
        raise NotImplementedError("wire TTS streaming here")


class DigitalHumanGateway:
    """Voice + digital-human orchestration with interruption and fallback."""

    def __init__(self, asr: ASRProvider, tts: TTSProvider) -> None:
        self.asr = asr
        self.tts = tts
        self.sessions: dict[str, VoiceSession] = {}

    def open(self, session_id: str, tenant_id: str) -> VoiceSession:
        session = VoiceSession(session_id=session_id, tenant_id=tenant_id, state=DigitalHumanState.LISTENING)
        self.sessions[session_id] = session
        return session

    async def on_audio(self, session_id: str, chunk: bytes) -> str:
        session = self.sessions[session_id]
        text = await self.asr.stream(chunk)
        session.asr_partial = text
        return text

    async def speak(self, session_id: str, text: str) -> bytes:
        session = self.sessions[session_id]
        session.state = DigitalHumanState.SPEAKING
        return await self.tts.synthesize(text)

    def interrupt(self, session_id: str) -> None:
        self.sessions[session_id].state = DigitalHumanState.INTERRUPTED