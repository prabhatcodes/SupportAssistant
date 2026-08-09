import re
from dataclasses import dataclass, field

TICKET_ID_RE = re.compile(r"(?:ticket\s*#?|#)(\d{3,6})", re.IGNORECASE)
BARE_ID_RE = re.compile(r"\b(4\d{2})\b")

KB_HINTS = (
    "how do i",
    "how to",
    "how can i",
    "what is the",
    "what are the",
    "why does",
    "why is",
    "set up",
    "setup",
    "configure",
    "troubleshoot",
    "limit",
    "supported",
    "documentation",
    "policy",
)
AGG_HINTS = (
    "how many",
    "count",
    "number of",
    "breakdown",
    "average",
    "avg",
    "oldest",
    "most recent",
    "per category",
    "by status",
    "by category",
)
SUMMARY_HINTS = ("summarize", "summary", "condense", "tl;dr", "recap")
MULTI_STEP_HINTS = (
    " and then ",
    " then ",
    "compare",
    "similar",
    "related",
    "as well as",
    "also",
)


@dataclass
class RoutingDecision:
    tier: str
    intent: str
    ticket_ids: list[int]
    reasons: list[str] = field(default_factory=list)

    @property
    def reason_text(self) -> str:
        return "; ".join(self.reasons)


def extract_ticket_ids(query: str) -> list[int]:
    ids = [int(m) for m in TICKET_ID_RE.findall(query)]
    # "compare ticket 402 and 415" — bare numbers count once tickets are in play
    if "ticket" in query.lower():
        ids += [int(m) for m in BARE_ID_RE.findall(query)]
    seen: set[int] = set()
    out = []
    for i in ids:
        if i not in seen:
            seen.add(i)
            out.append(i)
    return out


def _count_questions(query: str) -> int:
    marks = query.count("?")
    if marks > 1:
        return marks
    # "X? also, what about Y" style with a single mark still reads as one question
    return max(marks, 1)


def detect_intents(query: str) -> list[str]:
    q = query.lower()
    intents = []
    if extract_ticket_ids(query):
        intents.append("ticket")
    if any(h in q for h in AGG_HINTS):
        intents.append("aggregate")
    if any(h in q for h in SUMMARY_HINTS):
        intents.append("summarize")
    if any(h in q for h in KB_HINTS) or not intents:
        intents.append("kb")
    return intents


def classify(query: str) -> RoutingDecision:
    q = query.lower()
    ticket_ids = extract_ticket_ids(query)
    intents = detect_intents(query)
    reasons = []
    pro = False

    if _count_questions(query) > 1:
        pro = True
        reasons.append("multiple distinct questions")
    if len(ticket_ids) > 1:
        pro = True
        reasons.append(f"references {len(ticket_ids)} tickets")
    if "ticket" in intents and ("kb" in intents or "aggregate" in intents) and len(intents) > 1:
        # kb is appended as a fallback intent; only count it when a kb hint actually matched
        if any(h in q for h in KB_HINTS) or "aggregate" in intents:
            pro = True
            reasons.append("needs ticket lookup plus retrieval/aggregation")
    if "summarize" in intents and any(h in q for h in MULTI_STEP_HINTS):
        pro = True
        reasons.append("summarization over related items")

    if not pro:
        reasons.append("single-step query")

    if len(intents) == 1:
        intent = intents[0]
    else:
        intent = "mixed"

    return RoutingDecision(
        tier="pro" if pro else "flash",
        intent=intent,
        ticket_ids=ticket_ids,
        reasons=reasons,
    )
