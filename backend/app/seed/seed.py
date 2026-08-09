from datetime import datetime

from sqlalchemy import select

from app.db import db_session
from app.embeddings import embed
from app.models import KbChunk, KbDocument, Ticket
from app.seed.data import KB_DOCS, TICKETS


def _dt(value: str | None) -> datetime | None:
    if value is None:
        return None
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


def chunk_content(content: str, max_chars: int = 700) -> list[str]:
    paras = [p.strip() for p in content.split("\n\n") if p.strip()]
    chunks: list[str] = []
    current = ""
    for p in paras:
        if current and len(current) + len(p) > max_chars:
            chunks.append(current)
            current = p
        else:
            current = f"{current}\n\n{p}" if current else p
    if current:
        chunks.append(current)
    return chunks


def run() -> None:
    with db_session() as db:
        if db.scalar(select(Ticket.id).limit(1)) is not None:
            print("already seeded, skipping")
            return

        for t in TICKETS:
            db.add(
                Ticket(
                    id=t["id"],
                    subject=t["subject"],
                    body=t["body"],
                    status=t["status"],
                    category=t["category"],
                    created_at=_dt(t["created_at"]),
                    resolved_at=_dt(t["resolved_at"]),
                )
            )

        doc_vectors = embed([f"{d['title']}\n\n{d['content']}" for d in KB_DOCS])
        for doc, vec in zip(KB_DOCS, doc_vectors, strict=True):
            db.add(
                KbDocument(id=doc["id"], title=doc["title"], content=doc["content"], embedding=vec)
            )
            # no relationship() on these models, so force the parent row in first
            db.flush()
            chunks = chunk_content(doc["content"])
            chunk_vectors = embed(chunks)
            for i, (text, cvec) in enumerate(zip(chunks, chunk_vectors, strict=True)):
                db.add(KbChunk(doc_id=doc["id"], chunk_index=i, chunk_text=text, embedding=cvec))

        print(f"seeded {len(TICKETS)} tickets, {len(KB_DOCS)} kb docs")


if __name__ == "__main__":
    run()
