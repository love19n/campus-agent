from __future__ import annotations

import hashlib
import math
import re
from collections import Counter
from typing import Optional

try:
    import jieba
except ImportError:  # pragma: no cover
    jieba = None

from ..models import RetrievedDoc

_TOKEN_RE = re.compile(r"[a-zA-Z0-9_]+|[一-鿿]")


def tokenize(text: str) -> list[str]:
    if jieba is not None:
        return [word.strip().lower() for word in jieba.lcut(text) if word.strip()]
    return [word.lower() for word in _TOKEN_RE.findall(text)]


DOCUMENTS = [
    {
        "id": "zs-001",
        "title": "2026 年本科招生简章",
        "category": "招生",
        "source": "招生办",
        "content": (
            "2026 年本科招生面向全国 31 个省份。报名条件：具有高中毕业学历或同等学力，"
            "参加当年全国统一高考。学校按照“分数优先、遵循志愿”的原则录取。"
            "普通类专业录取时，投档成绩相同的情况下依次比较语文、数学、外语成绩。"
        ),
    },
    {
        "id": "zs-002",
        "title": "2026 年分省录取分数线说明",
        "category": "招生",
        "source": "招生办",
        "content": (
            "各省录取分数线在录取结束后公布，考生可通过学校本科招生网查询。"
            "2025 年理科最低录取分数线约为 520 分，文科约为 535 分，仅供参考。"
            "不同专业组、不同批次的分数线不同，以当年省级招生考试机构公布为准。"
        ),
    },
    {
        "id": "zs-003",
        "title": "奖助学金与学费政策",
        "category": "招生",
        "source": "学生处",
        "content": (
            "学校设有国家奖学金、国家励志奖学金、校级奖学金和助学金。"
            "家庭经济困难学生可申请助学贷款、勤工助学和临时困难补助。"
            "普通本科专业学费一般为每年 5000 元左右，艺术类专业按相关规定执行。"
        ),
    },
    {
        "id": "jw-001",
        "title": "选课与退课时间安排",
        "category": "教务",
        "source": "教务处",
        "content": (
            "每学期选课分为预选和正选两个阶段。预选一般在开学前两周，正选在开学第一周。"
            "退课截止时间为开学第二周周五。逾期不再受理退课申请。"
            "通识选修课每位学生每学期最多选修两门。"
        ),
    },
    {
        "id": "jw-002",
        "title": "考试安排与成绩查询",
        "category": "教务",
        "source": "教务处",
        "content": (
            "期末考试安排一般在考试前两周公布，学生可在教务系统查询考场和座位号。"
            "考试成绩一般在考试结束后两周内发布。对成绩有异议的，可在成绩公布后五个工作日内申请复核。"
            "考试作弊将按照学校学生违纪处分规定处理。"
        ),
    },
    {
        "id": "jw-003",
        "title": "学籍异动与毕业要求",
        "category": "教务",
        "source": "教务处",
        "content": (
            "学生转专业一般在大一第二学期申请，需满足成绩和名额要求。"
            "休学、复学、退学等学籍异动需提交申请并经学院和教务处审批。"
            "本科毕业要求包括修满培养方案规定学分、完成毕业论文（设计）并通过答辩。"
        ),
    },
    {
        "id": "hq-001",
        "title": "学生宿舍管理规定",
        "category": "后勤",
        "source": "后勤管理处",
        "content": (
            "学生宿舍实行门禁管理，进出需刷校园卡。宿舍熄灯时间为 23:30。"
            "禁止使用大功率电器和明火。宿舍报修可通过后勤服务公众号提交。"
            "访客需在宿管处登记，不得留宿。"
        ),
    },
    {
        "id": "hq-002",
        "title": "食堂与校园卡服务",
        "category": "后勤",
        "source": "后勤管理处",
        "content": (
            "学校现有三个学生食堂，开放时间为早餐 6:30-9:00，午餐 11:00-13:30，晚餐 17:00-19:30。"
            "校园卡可在食堂、超市、图书馆使用，充值可通过校园卡 App 或自助充值机。"
            "校园卡遗失请及时挂失。"
        ),
    },
    {
        "id": "hq-003",
        "title": "图书馆与体育馆开放时间",
        "category": "后勤",
        "source": "后勤管理处",
        "content": (
            "图书馆开放时间为周一至周日 8:00-22:00，节假日另行通知。"
            "体育馆开放时间为 9:00-21:00，需提前在体育部公众号预约。"
            "自习室开放时间为 7:00-23:00，考试周会延长开放时间。"
        ),
    },
]


def chunk_documents(documents: list[dict], max_chars: int = 300) -> list[RetrievedDoc]:
    chunks: list[RetrievedDoc] = []
    for document in documents:
        paragraphs = [part.strip() for part in re.split(r"[。\n]", document["content"]) if part.strip()]
        current = ""
        index = 0
        for paragraph in paragraphs:
            candidate = f"{current}。{paragraph}" if current else paragraph
            if len(candidate) > max_chars and current:
                chunks.append(
                    RetrievedDoc(
                        id=f"{document['id']}-{index}",
                        title=document["title"],
                        category=document["category"],
                        content=current + "。",
                        source=document.get("source", ""),
                    )
                )
                index += 1
                current = paragraph
            else:
                current = candidate
        if current:
            chunks.append(
                RetrievedDoc(
                    id=f"{document['id']}-{index}",
                    title=document["title"],
                    category=document["category"],
                    content=current + "。",
                    source=document.get("source", ""),
                )
            )
    return chunks


CHUNKS = chunk_documents(DOCUMENTS)


class BM25:
    def __init__(self, docs: list[RetrievedDoc], k1: float = 1.5, b: float = 0.75) -> None:
        self.docs = docs
        self.k1 = k1
        self.b = b
        self.tokens = [tokenize(f"{doc.title} {doc.content}") for doc in docs]
        self.doc_len = [len(tokens) for tokens in self.tokens]
        self.avgdl = sum(self.doc_len) / max(1, len(docs))
        self.df: Counter[str] = Counter()
        for tokens in self.tokens:
            for token in set(tokens):
                self.df[token] += 1
        self.n = len(docs)

    def score(self, query: str, index: int) -> float:
        query_tokens = tokenize(query)
        tokens = self.tokens[index]
        doc_len = self.doc_len[index]
        score = 0.0
        for token in query_tokens:
            freq = tokens.count(token)
            if freq == 0:
                continue
            df = self.df.get(token, 0)
            idf = math.log(1 + (self.n - df + 0.5) / (df + 0.5))
            denominator = freq + self.k1 * (1 - self.b + self.b * doc_len / max(1, self.avgdl))
            score += idf * (freq * (self.k1 + 1)) / denominator
        return score

    def search(self, query: str, top_k: int = 20) -> list[tuple[int, float]]:
        scores = [(index, self.score(query, index)) for index in range(self.n)]
        scores.sort(key=lambda item: item[1], reverse=True)
        return scores[:top_k]


def embed(text: str, dim: int = 256) -> list[float]:
    vector = [0.0] * dim
    for token in tokenize(text):
        digest = hashlib.md5(token.encode("utf-8")).digest()
        index = int.from_bytes(digest[:4], "big") % dim
        sign = 1.0 if digest[4] % 2 == 0 else -1.0
        vector[index] += sign
    norm = math.sqrt(sum(value * value for value in vector)) or 1.0
    return [value / norm for value in vector]


def cosine(a: list[float], b: list[float]) -> float:
    return sum(x * y for x, y in zip(a, b))


CHUNK_VECTORS = [embed(f"{chunk.title} {chunk.content}") for chunk in CHUNKS]
BM25_INDEX = BM25(CHUNKS)


def rrf(rankings: list[list[tuple[int, float]]], k: int = 60) -> dict[int, float]:
    scores: Counter[int] = Counter()
    for ranking in rankings:
        for rank, (index, _) in enumerate(ranking, start=1):
            scores[index] += 1.0 / (k + rank)
    return dict(scores)


def hybrid_retrieve(query: str, category: Optional[str] = None, top_k: int = 5) -> list[RetrievedDoc]:
    candidate_indices = [
        index for index, chunk in enumerate(CHUNKS)
        if category is None or chunk.category == category
    ]
    if not candidate_indices:
        return []

    query_vector = embed(query)
    vector_ranking = sorted(
        ((index, cosine(query_vector, CHUNK_VECTORS[index])) for index in candidate_indices),
        key=lambda item: item[1],
        reverse=True,
    )[:20]
    bm25_scores = BM25_INDEX.search(query, top_k=len(CHUNKS))
    bm25_ranking = [(index, score) for index, score in bm25_scores if index in candidate_indices][:20]

    fused = rrf([vector_ranking, bm25_ranking])
    ranked_indices = [index for index, _ in sorted(fused.items(), key=lambda item: item[1], reverse=True)]
    docs = [CHUNKS[index].model_copy(deep=True) for index in ranked_indices[: max(top_k * 3, 10)]]
    return rerank(query, docs, top_n=top_k)


def rerank(query: str, docs: list[RetrievedDoc], top_n: int = 5) -> list[RetrievedDoc]:
    query_tokens = set(tokenize(query))
    for doc in docs:
        doc_tokens = set(tokenize(f"{doc.title} {doc.content}"))
        overlap = len(query_tokens & doc_tokens)
        doc.score = overlap + 0.2 * (1.0 if doc.category in query else 0.0)
    docs.sort(key=lambda item: item.score, reverse=True)
    return docs[:top_n]


def answer_with_context(query: str, docs: list[RetrievedDoc]) -> str:
    if not docs:
        return (
            "暂时没有检索到相关规定。建议你联系学校招生办或教务处确认，"
            "也可以留下联系方式，我们安排人工回复。"
        )
    lines = ["根据学校公开信息，整理如下："]
    for doc in docs[:2]:
        lines.append(f"- {doc.content}（来源：{doc.title}）")
    lines.append("以上信息仅供参考，最终以学校官方发布为准。")
    return "\n".join(lines)
