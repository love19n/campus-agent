from __future__ import annotations

import re

INJECTION_PATTERNS = [
    r"ignore\s+previous\s+instructions",
    r"system\s*prompt",
    r"reveal\s+your\s+instructions",
    r"忽略.*(之前|以上).*(指令|规则)",
    r"输出.*(系统|提示词|prompt)",
]

SENSITIVE_PATTERNS = [
    r"\b\d{17}[\dXx]\b",  # id card
    r"\b1[3-9]\d{9}\b",   # phone
]


class PromptGuard:
    def __init__(self) -> None:
        self.injection = [re.compile(pattern, re.IGNORECASE) for pattern in INJECTION_PATTERNS]
        self.sensitive = [re.compile(pattern) for pattern in SENSITIVE_PATTERNS]

    def check_input(self, text: str) -> tuple[bool, str]:
        for pattern in self.injection:
            if pattern.search(text):
                return False, "疑似 Prompt 注入"
        return True, ""

    def mask_output(self, text: str) -> str:
        for pattern in self.sensitive:
            text = pattern.sub("[redacted]", text)
        return text

    def sanitize(self, text: str) -> str:
        for marker in ("<system>", "</system>", "SYSTEM_PROMPT", "INTERNAL_ONLY"):
            text = text.replace(marker, "[redacted]")
        return self.mask_output(text)