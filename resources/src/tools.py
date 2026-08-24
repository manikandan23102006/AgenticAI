"""Classroom-safe tools for LangGraph agent examples."""
from __future__ import annotations
import csv, json, math, os
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List, Any

DATA_DIR = Path(__file__).resolve().parents[1] / "data"


def get_current_timestamp() -> str:
    """Return the current timestamp in ISO 8601 format (UTC)."""
    return datetime.now(timezone.utc).isoformat()


def calculator(expression: str) -> str:
    """Evaluate simple arithmetic only. Deliberately blocks names, imports and attributes."""
    allowed = set("0123456789+-*/(). %")
    if any(ch not in allowed for ch in expression):
        return "Blocked: calculator accepts only simple arithmetic characters."
    try:
        return str(eval(expression, {"__builtins__": {}}, {}))
    except Exception as exc:
        return f"Calculator error: {exc}"


def pick_rate(items_picked: float, hours: float) -> Dict[str, Any]:
    if hours <= 0:
        return {"error": "hours must be greater than zero"}
    rate = items_picked / hours
    return {
        "items_picked": items_picked,
        "hours": hours,
        "pick_rate_per_hour": round(rate, 2),
        "interpretation_warning": "Do not use this metric alone for judging a person. Add safety, quality, task mix, training, fatigue, equipment, and human review."
    }


def load_knowledge_base() -> List[Dict[str, str]]:
    with open(DATA_DIR / "agentic_ai_knowledge_base.csv", newline='', encoding='utf-8') as f:
        return list(csv.DictReader(f))


def knowledge_lookup(query: str, top_k: int = 3) -> List[Dict[str, str]]:
    rows = load_knowledge_base()
    tokens = {t.lower().strip('.,;:()') for t in query.split() if len(t) > 2}
    scored = []
    for row in rows:
        text = f"{row['topic']} {row['source_type']} {row['content']}".lower()
        score = sum(1 for t in tokens if t in text)
        if score:
            scored.append((score, row))
    scored.sort(key=lambda x: x[0], reverse=True)
    return [r for _, r in scored[:top_k]] or rows[:top_k]


def retrieve_observations(area: str = "all") -> List[Dict[str, str]]:
    with open(DATA_DIR / "amazon_visit_observation_examples.csv", newline='', encoding='utf-8') as f:
        rows = list(csv.DictReader(f))
    if area.lower() == "all":
        return rows
    return [r for r in rows if area.lower() in r['area'].lower()]


def risk_assessment(user_request: str) -> Dict[str, str]:
    risky_terms = ["performance", "disciplinary", "fire", "dismiss", "approve", "override", "safety", "personal data", "employee", "named"]
    lower = user_request.lower()
    hits = [t for t in risky_terms if t in lower]
    risk = "high" if hits else "medium" if any(w in lower for w in ["policy", "exception", "quality", "escalate"]) else "low"
    return {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "risk": risk,
        "signals": ", ".join(hits) or "none",
        "recommendation": "human_review" if risk == "high" else "continue_with_logging"
    }


def human_review_packet(proposed_action: str, evidence: str, risk: str) -> Dict[str, str]:
    return {
        "status": "requires_human_review",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "risk": risk,
        "proposed_action": proposed_action,
        "evidence": evidence,
        "review_options": "approve | edit | reject",
        "note": "In class, the student or facilitator acts as the reviewer. In production, connect this to an authenticated review workflow."
    }


def retrieve_packing_exceptions(sp00_id: Optional[str] = None) -> List[Dict[str, str]]:
    with open(DATA_DIR / "amazon_packing_exceptions.csv", newline='', encoding='utf-8') as f:
        rows = list(csv.DictReader(f))
    if sp00_id:
        return [r for r in rows if r['sp00_id'].upper() == sp00_id.upper()]
    return rows


def diagnose_slam_exception(
    actual_weight_g: float,
    expected_weight_g: float,
    hazmat_flag: bool = False,
    exception_type: str = "weight_discrepancy"
) -> Dict[str, Any]:
    """Diagnose a SLAM packaging exception and calculate weight variance & SOP guidance."""
    weight_delta_g = round(actual_weight_g - expected_weight_g, 2)
    
    if hazmat_flag or exception_type.lower() == "hazmat_missing":
        category = "Hazmat Compliance Violation"
        sop = "DO NOT SHIP. Apply mandatory UN3481 Lithium Battery / Hazmat label or route parcel to Problem Solve (Psolve) safety desk."
        recommended_action = "Escalate for mandatory human safety review and sticker verification."
        risk = "high"
    elif abs(weight_delta_g) > 200:
        category = "Severe Weight Discrepancy"
        if weight_delta_g < 0:
            sop = f"Parcel is {abs(weight_delta_g)}g lighter than manifest expected weight. High probability of missing item."
            recommended_action = "Open parcel, audit manifest against physical items, and repack."
        else:
            sop = f"Parcel is {weight_delta_g}g heavier than manifest expected weight. High probability of extra/incorrect item."
            recommended_action = "Open parcel, remove extraneous item, re-weigh, and manifest."
        risk = "high" if abs(weight_delta_g) > 400 else "medium"
    elif exception_type.lower() == "box_size_mismatch":
        category = "Box Dimensions Penalty"
        sop = "Box size exceeds volumetric optimization limits for order contents."
        recommended_action = "Downsize box to recommended N5/A5 size and re-manifest."
        risk = "low"
    elif exception_type.lower() == "barcode_unreadable":
        category = "SP00 Scan Failure"
        sop = "Automated scanner failed to decode SP00 barcode."
        recommended_action = "Reprint fresh SP00 shipping barcode, affix flat to top surface, and re-scan."
        risk = "low"
    else:
        category = "Standard Packaging Exception"
        sop = "Minor weight/dimensions variance within initial tolerance threshold."
        recommended_action = "Re-weigh on calibrated scale and process manual manifest override."
        risk = "low"

    return {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "category": category,
        "weight_delta_g": weight_delta_g,
        "sop_guidance": sop,
        "recommended_action": recommended_action,
        "risk": risk
    }


