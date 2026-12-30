from __future__ import annotations

import csv
import io
import sqlite3
from contextlib import closing
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Optional

VALID_STATUSES = ("new", "in_progress", "demo_scheduled", "closed")
CSV_COLUMNS = (
    "id",
    "created_at",
    "updated_at",
    "status",
    "updated_by",
    "user_id",
    "username",
    "full_name",
    "lang",
    "source",
    "task_type",
    "channels_count",
    "features",
    "task_description",
    "contact_info",
)


def _utc_now() -> str:
    """Повертає поточний UTC-час у форматі ISO-8601 з точністю до секунд."""
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


class LeadStorage:
    """SQLite-сховище користувачів та лідів для бота Pulsar Air."""

    def __init__(self, db_path: Path) -> None:
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_db()

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(str(self.db_path), timeout=30.0)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA journal_mode=WAL;")
        conn.execute("PRAGMA foreign_keys=ON;")
        return conn

    def _init_db(self) -> None:
        with closing(self._connect()) as conn:
            with conn:
                conn.execute(
                    """
                    CREATE TABLE IF NOT EXISTS users (
                        user_id INTEGER PRIMARY KEY,
                        username TEXT,
                        full_name TEXT,
                        lang TEXT NOT NULL DEFAULT 'uk',
                        created_at TEXT NOT NULL,
                        updated_at TEXT NOT NULL
                    )
                    """
                )
                conn.execute(
                    """
                    CREATE TABLE IF NOT EXISTS leads (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        user_id INTEGER NOT NULL,
                        username TEXT,
                        full_name TEXT,
                        lang TEXT NOT NULL,
                        source TEXT NOT NULL DEFAULT '',
                        task_type TEXT NOT NULL,
                        channels_count TEXT NOT NULL,
                        features TEXT NOT NULL,
                        task_description TEXT NOT NULL,
                        contact_info TEXT NOT NULL,
                        status TEXT NOT NULL DEFAULT 'new',
                        updated_by TEXT,
                        created_at TEXT NOT NULL,
                        updated_at TEXT NOT NULL
                    )
                    """
                )
                cols = {
                    row["name"]
                    for row in conn.execute("PRAGMA table_info(leads)").fetchall()
                }
                if "source" not in cols:
                    conn.execute(
                        "ALTER TABLE leads ADD COLUMN source TEXT NOT NULL DEFAULT ''"
                    )

    def get_user_lang(self, user_id: int) -> str | None:
        """Повертає мову користувача або None, якщо запис відсутній."""
        with closing(self._connect()) as conn:
            row = conn.execute(
                "SELECT lang FROM users WHERE user_id = ?",
                (user_id,),
            ).fetchone()
            return str(row["lang"]) if row is not None else None

    def upsert_user(
        self,
        user_id: int,
        username: str = "",
        full_name: str = "",
        lang: str | None = None,
    ) -> str:
        """Створює або оновлює користувача; зберігає наявну мову, якщо lang=None."""
        now = _utc_now()
        with closing(self._connect()) as conn:
            with conn:
                existing = conn.execute(
                    "SELECT lang FROM users WHERE user_id = ?",
                    (user_id,),
                ).fetchone()
                if existing is not None:
                    effective_lang: str = (
                        lang if lang is not None else str(existing["lang"])
                    )
                    conn.execute(
                        """
                        UPDATE users
                        SET username = ?, full_name = ?, lang = ?, updated_at = ?
                        WHERE user_id = ?
                        """,
                        (username, full_name, effective_lang, now, user_id),
                    )
                else:
                    effective_lang = lang if lang is not None else "uk"
                    conn.execute(
                        """
                        INSERT INTO users (
                            user_id, username, full_name, lang, created_at, updated_at
                        )
                        VALUES (?, ?, ?, ?, ?, ?)
                        """,
                        (user_id, username, full_name, effective_lang, now, now),
                    )
        return effective_lang

    def set_user_lang(
        self,
        user_id: int,
        lang: str,
        username: str = "",
        full_name: str = "",
    ) -> None:
        """Встановлює мову користувача (створює запис за потреби)."""
        self.upsert_user(
            user_id=user_id,
            username=username,
            full_name=full_name,
            lang=lang,
        )

    def create_lead(
        self,
        *,
        user_id: int,
        username: str,
        full_name: str,
        lang: str,
        task_type: str,
        channels_count: str,
        features: str,
        task_description: str,
        contact_info: str,
        source: str = "",
    ) -> dict[str, Any]:
        """Створює новий лід зі статусом 'new' і повертає повний словник запису."""
        now = _utc_now()
        with closing(self._connect()) as conn:
            with conn:
                cursor = conn.execute(
                    """
                    INSERT INTO leads (
                        user_id,
                        username,
                        full_name,
                        lang,
                        source,
                        task_type,
                        channels_count,
                        features,
                        task_description,
                        contact_info,
                        status,
                        updated_by,
                        created_at,
                        updated_at
                    )
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'new', NULL, ?, ?)
                    """,
                    (
                        user_id,
                        username,
                        full_name,
                        lang,
                        source,
                        task_type,
                        channels_count,
                        features,
                        task_description,
                        contact_info,
                        now,
                        now,
                    ),
                )
                lead_id = int(cursor.lastrowid)
            row = conn.execute(
                "SELECT * FROM leads WHERE id = ?",
                (lead_id,),
            ).fetchone()
        return dict(row)  # type: ignore[arg-type]

    def get_lead(self, lead_id: int) -> dict[str, Any] | None:
        """Повертає лід за ID або None, якщо його не знайдено."""
        with closing(self._connect()) as conn:
            row = conn.execute(
                "SELECT * FROM leads WHERE id = ?",
                (lead_id,),
            ).fetchone()
        return dict(row) if row is not None else None

    def list_leads(
        self,
        limit: int = 10,
        status: str | None = None,
    ) -> list[dict[str, Any]]:
        """Повертає останні ліди (від новіших до старіших), limit у межах 1..100."""
        if status is not None and status not in VALID_STATUSES:
            raise ValueError(
                f"Некоректний статус {status!r}. Дозволені: {', '.join(VALID_STATUSES)}"
            )
        clamped = max(1, min(100, int(limit)))
        with closing(self._connect()) as conn:
            if status is not None:
                rows = conn.execute(
                    "SELECT * FROM leads WHERE status = ? ORDER BY id DESC LIMIT ?",
                    (status, clamped),
                ).fetchall()
            else:
                rows = conn.execute(
                    "SELECT * FROM leads ORDER BY id DESC LIMIT ?",
                    (clamped,),
                ).fetchall()
        return [dict(row) for row in rows]

    def update_lead_status(
        self,
        lead_id: int,
        status: str,
        updated_by: str,
    ) -> dict[str, Any] | None:
        """Оновлює статус ліда або повертає None, якщо лід не знайдено."""
        if status not in VALID_STATUSES:
            raise ValueError(
                f"Некоректний статус {status!r}. Дозволені: {', '.join(VALID_STATUSES)}"
            )
        now = _utc_now()
        with closing(self._connect()) as conn:
            with conn:
                cursor = conn.execute(
                    """
                    UPDATE leads
                    SET status = ?, updated_by = ?, updated_at = ?
                    WHERE id = ?
                    """,
                    (status, updated_by, now, lead_id),
                )
                if cursor.rowcount == 0:
                    return None
            row = conn.execute(
                "SELECT * FROM leads WHERE id = ?",
                (lead_id,),
            ).fetchone()
        return dict(row) if row is not None else None

    def get_stats(self) -> dict[str, Any]:
        """Повертає зведену статистику користувачів і лідів."""
        cutoff = (datetime.now(timezone.utc) - timedelta(days=7)).isoformat(
            timespec="seconds"
        )
        with closing(self._connect()) as conn:
            total_users_row = conn.execute(
                "SELECT COUNT(*) AS cnt FROM users"
            ).fetchone()
            total_users = int(total_users_row["cnt"]) if total_users_row else 0

            users_by_lang: dict[str, int] = {}
            for row in conn.execute(
                "SELECT lang, COUNT(*) AS cnt FROM users GROUP BY lang"
            ).fetchall():
                users_by_lang[str(row["lang"])] = int(row["cnt"])

            total_leads_row = conn.execute(
                "SELECT COUNT(*) AS cnt FROM leads"
            ).fetchone()
            total_leads = int(total_leads_row["cnt"]) if total_leads_row else 0

            leads_by_status: dict[str, int] = {status: 0 for status in VALID_STATUSES}
            for row in conn.execute(
                "SELECT status, COUNT(*) AS cnt FROM leads GROUP BY status"
            ).fetchall():
                leads_by_status[str(row["status"])] = int(row["cnt"])

            recent_row = conn.execute(
                "SELECT COUNT(*) AS cnt FROM leads WHERE created_at >= ?",
                (cutoff,),
            ).fetchone()
            leads_last_7_days = int(recent_row["cnt"]) if recent_row else 0

        return {
            "total_users": total_users,
            "users_by_lang": users_by_lang,
            "total_leads": total_leads,
            "leads_by_status": leads_by_status,
            "leads_last_7_days": leads_last_7_days,
        }

    def export_leads_csv(self) -> bytes:
        """Експортує всі ліди (від новіших до старіших) у CSV UTF-8 з BOM."""
        with closing(self._connect()) as conn:
            rows = conn.execute(
                "SELECT * FROM leads ORDER BY id DESC"
            ).fetchall()

        buf = io.StringIO()
        writer = csv.DictWriter(
            buf,
            fieldnames=CSV_COLUMNS,
            extrasaction="ignore",
            lineterminator="\n",
        )
        writer.writeheader()
        for row in rows:
            writer.writerow(dict(row))
        return buf.getvalue().encode("utf-8-sig")
