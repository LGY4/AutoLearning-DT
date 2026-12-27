"""Learning resource hub — unified aggregation of generated learning resources.

AutoLearning adds a single "resource center" surface on top of AutoLearning's
existing owners. Every item here is read through the same functions the
feature routers use (books, reading materials, Co-Writer documents, favorites,
question bank, knowledge bases), so the hub never invents data of its own and
always reflects what the learner actually generated.

Mounted at ``/api/resource-hub`` via ``deeptutor/modules/manifests/server.json``.
"""

from __future__ import annotations

import asyncio
import logging
from datetime import datetime, timezone
from typing import Any, Awaitable, Callable

from fastapi import APIRouter, Query

logger = logging.getLogger(__name__)
router = APIRouter()

RESOURCE_TYPES = ("book", "reading", "document", "notebook", "question", "knowledge_base")


def _epoch(value: Any) -> float | None:
    """Coerce epoch numbers and ISO-8601 strings to epoch seconds."""
    if value is None or value == "":
        return None
    if isinstance(value, bool):
        return None
    if isinstance(value, (int, float)):
        return float(value)
    if isinstance(value, str):
        try:
            return float(value)
        except ValueError:
            pass
        try:
            parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
        except ValueError:
            return None
        if parsed.tzinfo is None:
            parsed = parsed.replace(tzinfo=timezone.utc)
        return parsed.timestamp()
    return None


def _text(value: Any) -> str:
    return value.strip() if isinstance(value, str) else ""


def _item(
    *,
    kind: str,
    raw_id: Any,
    title: str,
    summary: str = "",
    created_at: Any = None,
    updated_at: Any = None,
    href: str = "",
    tags: Any = None,
    meta: dict[str, Any] | None = None,
) -> dict[str, Any]:
    created = _epoch(created_at)
    updated = _epoch(updated_at)
    return {
        "id": f"{kind}:{raw_id}",
        "type": kind,
        "title": _text(title) or "未命名资源",
        "summary": _text(summary),
        "created_at": created,
        "updated_at": updated if updated is not None else created,
        "href": href,
        "tags": [str(tag).strip() for tag in (tags or []) if _text(str(tag))],
        "meta": meta or {},
    }


def _row(obj: Any) -> dict[str, Any]:
    if isinstance(obj, dict):
        return obj
    if hasattr(obj, "model_dump"):
        return obj.model_dump()
    return dict(obj)


async def _books() -> list[dict[str, Any]]:
    from deeptutor.api.routers.book import list_books

    data = await list_books()
    items = []
    for book in data.get("books", []):
        row = _row(book)
        items.append(
            _item(
                kind="book",
                raw_id=row.get("id"),
                title=row.get("title") or "",
                summary=row.get("description") or "",
                created_at=row.get("created_at"),
                updated_at=row.get("updated_at"),
                href=f"/learning/books/{row.get('id')}",
                tags=[s.get("label") or s.get("name") for s in (row.get("sources") or []) if isinstance(s, dict)],
                meta={
                    "page_count": row.get("page_count", 0),
                    "chapter_count": row.get("chapter_count", 0),
                    "status": row.get("status"),
                    "knowledge_bases": row.get("knowledge_bases") or [],
                    "reading": row.get("reading"),
                },
            )
        )
    return items


async def _reading_materials() -> list[dict[str, Any]]:
    from deeptutor.api.routers.reading import list_library_materials

    data = await list_library_materials(search="", status=None, library_filter="all")
    items = []
    for material in data.get("materials", []):
        row = _row(material)
        collection_names = [
            c.get("name") or c.get("title") or ""
            for c in (row.get("collections") or [])
            if isinstance(c, dict)
        ]
        items.append(
            _item(
                kind="reading",
                raw_id=row.get("material_id"),
                title=row.get("title") or row.get("filename") or "",
                summary=(row.get("source_url") or ", ".join(n for n in collection_names if n) or row.get("filename") or ""),
                created_at=row.get("created_at"),
                updated_at=row.get("updated_at") or row.get("last_opened_at"),
                href="/learning/reading/materials",
                tags=[row.get("source_kind")],
                meta={
                    "status": row.get("status"),
                    "source_kind": row.get("source_kind"),
                    "unit_count": row.get("unit_count"),
                    "size_bytes": row.get("size_bytes"),
                    "collections": collection_names,
                },
            )
        )
    return items


async def _documents() -> list[dict[str, Any]]:
    from deeptutor.api.routers.co_writer import list_documents

    data = await list_documents()
    items = []
    for document in data.get("documents", []):
        row = _row(document)
        items.append(
            _item(
                kind="document",
                raw_id=row.get("id"),
                title=row.get("title") or "",
                summary=row.get("preview") or "",
                created_at=row.get("created_at"),
                updated_at=row.get("updated_at"),
                href=f"/co-writer/{row.get('id')}",
                tags=[row.get("icon")] if row.get("icon") else [],
                meta={"pinned": bool(row.get("pinned")), "revision": row.get("revision", 0)},
            )
        )
    return items


async def _notebooks() -> list[dict[str, Any]]:
    from deeptutor.api.routers.notebook import list_notebooks

    data = await list_notebooks()
    items = []
    for notebook in data.get("notebooks", []):
        row = _row(notebook)
        items.append(
            _item(
                kind="notebook",
                raw_id=row.get("id"),
                title=row.get("name") or "",
                summary=row.get("description") or "",
                created_at=row.get("created_at"),
                updated_at=row.get("updated_at"),
                href=f"/notebooks/{row.get('id')}",
                tags=[row.get("icon")] if row.get("icon") else [],
                meta={"record_count": row.get("record_count", 0)},
            )
        )
    return items


async def _questions(search: str, limit: int) -> list[dict[str, Any]]:
    from deeptutor.api.routers.question_notebook import list_entries

    response = await list_entries(
        category_id=None,
        mistakes_only=False,
        uncategorized=False,
        bookmarked=None,
        is_correct=None,
        source="",
        material_id="",
        section_id="",
        assessment_type="",
        result="",
        mastery_path_id="",
        knowledge_point_id="",
        resolved=None,
        score_trend="",
        search=search,
        sort="recent",
        limit=limit,
        offset=0,
    )
    rows = response.items if hasattr(response, "items") else []
    items = []
    for entry in rows:
        row = _row(entry)
        question = _text(row.get("question"))
        items.append(
            _item(
                kind="question",
                raw_id=row.get("id"),
                title=question[:120],
                summary=row.get("explanation") or row.get("session_title") or "",
                created_at=row.get("created_at"),
                updated_at=row.get("updated_at") or row.get("created_at"),
                href="/space/questions",
                tags=[row.get("question_type"), row.get("difficulty"), row.get("material_title")],
                meta={
                    "question_type": row.get("question_type"),
                    "difficulty": row.get("difficulty"),
                    "result": row.get("result"),
                    "source": row.get("source"),
                    "attempt_count": row.get("attempt_count", 0),
                },
            )
        )
    return items


async def _knowledge_bases() -> list[dict[str, Any]]:
    from deeptutor.api.routers.knowledge import list_knowledge_bases

    data = await list_knowledge_bases()
    rows = data.get("knowledge_bases", data) if isinstance(data, dict) else data
    items = []
    for kb in rows or []:
        row = _row(kb)
        stats = row.get("statistics") or {}
        metadata = row.get("metadata") or {}
        items.append(
            _item(
                kind="knowledge_base",
                raw_id=row.get("name"),
                title=row.get("name") or "",
                summary=metadata.get("description") or "",
                updated_at=metadata.get("last_updated") or metadata.get("last_indexed_at"),
                href=f"/knowledge-bases/{row.get('name')}",
                tags=[metadata.get("embedding_model")] if metadata.get("embedding_model") else [],
                meta={
                    "documents": stats.get("raw_documents", 0),
                    "status": stats.get("status") or row.get("status"),
                    "rag_provider": stats.get("rag_provider"),
                    "is_default": bool(row.get("is_default")),
                },
            )
        )
    return items


@router.get("/items")
async def list_resource_items(
    q: str = Query(default="", max_length=200),
    type: str = Query(default="", max_length=40),
    limit: int = Query(default=120, ge=1, le=300),
) -> dict[str, Any]:
    """Every learning resource the learner generated, across all resource types."""
    search = q.strip()
    wanted = type.strip().lower()

    jobs: dict[str, Callable[[], Awaitable[list[dict[str, Any]]]]] = {
        "book": _books,
        "reading": _reading_materials,
        "document": _documents,
        "notebook": _notebooks,
        "question": lambda: _questions(search, min(limit, 200)),
        "knowledge_base": _knowledge_bases,
    }
    names = list(jobs)
    results = await asyncio.gather(*(jobs[name]() for name in names), return_exceptions=True)

    counts: dict[str, int] = {name: 0 for name in names}
    errors: dict[str, str] = {}
    collected: list[dict[str, Any]] = []
    for name, result in zip(names, results):
        if isinstance(result, BaseException):
            # One broken store must never blank the whole hub.
            logger.warning("resource-hub source %s failed: %s", name, result)
            errors[name] = str(result)[:200]
            continue
        counts[name] = len(result)
        collected.extend(result)

    if wanted:
        collected = [item for item in collected if item["type"] == wanted]
    if search:
        needle = search.lower()
        collected = [
            item
            for item in collected
            if needle in item["title"].lower()
            or needle in item["summary"].lower()
            or any(needle in tag.lower() for tag in item["tags"])
        ]

    collected.sort(
        key=lambda item: (
            item["updated_at"] if item["updated_at"] is not None else float("-inf"),
            item["title"],
        ),
        reverse=True,
    )
    total = len(collected)
    return {
        "items": collected[:limit],
        "total": total,
        "counts": counts,
        "errors": errors,
    }
