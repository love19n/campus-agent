from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class RouterDecision:
    route: str
    confidence: float
    reason: str
    alternatives: list[str] = field(default_factory=list)


class RouterAgent:
    """Rule-first router with LLM fallback. Keeps routing cheap and predictable."""

    RULES = {
        "tool": ["课表", "校历", "场馆", "开放时间", "预约", "图书馆", "体育馆", "自习室"],
        "admissions": ["招生", "录取", "分数线", "专业", "报名", "奖助学金", "学费"],
        "academic": ["选课", "退课", "考试", "成绩", "学籍", "毕业", "论文", "教务", "转专业"],
        "logistics": ["宿舍", "食堂", "校园卡", "报修", "后勤", "住宿", "门禁"],
    }

    def __init__(self, llm_classifier=None, threshold: float = 0.55) -> None:
        self.llm_classifier = llm_classifier
        self.threshold = threshold

    def route(self, query: str) -> RouterDecision:
        hits = {
            route: sum(1 for keyword in keywords if keyword in query)
            for route, keywords in self.RULES.items()
        }
        best_route, best_hits = max(hits.items(), key=lambda item: item[1])
        if best_hits > 0:
            return RouterDecision(best_route, min(0.99, 0.75 + 0.05 * best_hits), "keyword_rule")

        if self.llm_classifier:
            route, confidence = self.llm_classifier(query)
            if confidence >= self.threshold:
                return RouterDecision(route, confidence, "llm_classifier")

        return RouterDecision("general", 0.45, "fallback_general")