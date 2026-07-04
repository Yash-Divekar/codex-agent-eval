from __future__ import annotations

from pathlib import Path
from typing import Any

import aiosqlite

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
DB_PATH = DATA_DIR / "agent_eval.db"


async def get_db() -> aiosqlite.Connection:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    db = await aiosqlite.connect(DB_PATH)
    db.row_factory = aiosqlite.Row
    return db


def row_to_dict(row: aiosqlite.Row) -> dict[str, Any]:
    return dict(row)


async def init_db() -> None:
    db = await get_db()
    try:
        await db.execute(
            """
            CREATE TABLE IF NOT EXISTS runs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                trim_enabled INTEGER NOT NULL DEFAULT 0,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
        await db.execute(
            """
            CREATE TABLE IF NOT EXISTS turns (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                run_id INTEGER NOT NULL,
                turn_number INTEGER NOT NULL,
                tokens_before INTEGER NOT NULL,
                tokens_after INTEGER NOT NULL,
                grounding_score REAL NOT NULL,
                cost_usd REAL NOT NULL,
                timestamp TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (run_id) REFERENCES runs(id) ON DELETE CASCADE
            )
            """
        )
        await db.commit()
    finally:
        await db.close()


async def create_run(name: str, trim_enabled: bool) -> int:
    db = await get_db()
    try:
        cursor = await db.execute(
            "INSERT INTO runs (name, trim_enabled) VALUES (?, ?)",
            (name, int(trim_enabled)),
        )
        await db.commit()
        return int(cursor.lastrowid)
    finally:
        await db.close()


async def list_runs() -> list[dict[str, Any]]:
    db = await get_db()
    try:
        cursor = await db.execute(
            """
            SELECT
                r.id,
                r.name,
                r.trim_enabled,
                r.created_at,
                COUNT(t.id) AS turn_count,
                COALESCE(SUM(t.tokens_before - t.tokens_after), 0) AS tokens_saved,
                COALESCE(AVG(t.grounding_score), 0) AS avg_grounding_score,
                COALESCE(SUM(t.cost_usd), 0) AS total_cost_usd
            FROM runs r
            LEFT JOIN turns t ON t.run_id = r.id
            GROUP BY r.id
            ORDER BY r.created_at DESC, r.id DESC
            """
        )
        rows = await cursor.fetchall()
        return [row_to_dict(row) for row in rows]
    finally:
        await db.close()


async def get_turns(run_id: int) -> list[dict[str, Any]]:
    db = await get_db()
    try:
        cursor = await db.execute(
            """
            SELECT id, run_id, turn_number, tokens_before, tokens_after,
                   grounding_score, cost_usd, timestamp
            FROM turns
            WHERE run_id = ?
            ORDER BY turn_number ASC, id ASC
            """,
            (run_id,),
        )
        rows = await cursor.fetchall()
        return [row_to_dict(row) for row in rows]
    finally:
        await db.close()


async def create_turn(
    run_id: int,
    turn_number: int,
    tokens_before: int,
    tokens_after: int,
    grounding_score: float,
    cost_usd: float,
) -> int:
    db = await get_db()
    try:
        cursor = await db.execute("SELECT id FROM runs WHERE id = ?", (run_id,))
        if await cursor.fetchone() is None:
            raise ValueError(f"Run {run_id} does not exist")

        cursor = await db.execute(
            """
            INSERT INTO turns (
                run_id, turn_number, tokens_before, tokens_after,
                grounding_score, cost_usd
            )
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                run_id,
                turn_number,
                tokens_before,
                tokens_after,
                grounding_score,
                cost_usd,
            ),
        )
        await db.commit()
        return int(cursor.lastrowid)
    finally:
        await db.close()
