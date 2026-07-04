from __future__ import annotations

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from db import create_run, create_turn, get_turns, list_runs

router = APIRouter(prefix="/api")


class RunCreate(BaseModel):
    name: str = Field(..., min_length=1)
    trim_enabled: bool = False


class TurnCreate(BaseModel):
    turn_number: int = Field(..., ge=1)
    tokens_before: int = Field(..., ge=0)
    tokens_after: int = Field(..., ge=0)
    grounding_score: float = Field(..., ge=0, le=1)
    cost_usd: float = Field(..., ge=0)


@router.get("/runs")
async def runs() -> list[dict]:
    return await list_runs()


@router.get("/runs/{run_id}/turns")
async def run_turns(run_id: int) -> list[dict]:
    return await get_turns(run_id)


@router.post("/runs")
async def add_run(payload: RunCreate) -> dict[str, int]:
    run_id = await create_run(payload.name, payload.trim_enabled)
    return {"run_id": run_id}


@router.post("/runs/{run_id}/turns")
async def add_turn(run_id: int, payload: TurnCreate) -> dict[str, int]:
    try:
        turn_id = await create_turn(run_id=run_id, **payload.model_dump())
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    return {"turn_id": turn_id}


@router.get("/compare/{a}/{b}")
async def compare_runs(a: int, b: int) -> dict:
    left = await get_turns(a)
    right = await get_turns(b)
    if not left or not right:
        raise HTTPException(status_code=404, detail="Both runs need at least one turn")

    left_tokens = sum(turn["tokens_before"] for turn in left)
    right_tokens = sum(turn["tokens_before"] for turn in right)
    left_cost = sum(turn["cost_usd"] for turn in left)
    right_cost = sum(turn["cost_usd"] for turn in right)
    left_grounding = sum(turn["grounding_score"] for turn in left) / len(left)
    right_grounding = sum(turn["grounding_score"] for turn in right) / len(right)

    return {
        "run_a": a,
        "run_b": b,
        "tokens_saved": left_tokens - right_tokens,
        "cost_saved": round(left_cost - right_cost, 8),
        "grounding_diff": round(right_grounding - left_grounding, 4),
        "a": {
            "turns": left,
            "total_tokens": left_tokens,
            "total_cost": round(left_cost, 8),
            "avg_grounding": round(left_grounding, 4),
        },
        "b": {
            "turns": right,
            "total_tokens": right_tokens,
            "total_cost": round(right_cost, 8),
            "avg_grounding": round(right_grounding, 4),
        },
    }
