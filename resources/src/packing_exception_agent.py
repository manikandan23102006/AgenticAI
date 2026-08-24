"""Amazon Packing Exception Assistant Agent built with LangGraph and ProviderRouter."""
from __future__ import annotations

import json
from typing import Dict, List, Any, Optional, TypedDict, Literal
from langgraph.graph import StateGraph, START, END

try:
    from .tools import (
        diagnose_slam_exception,
        risk_assessment,
        human_review_packet,
        retrieve_packing_exceptions,
    )
    from .providers import ProviderRouter
except ImportError:
    from tools import (
        diagnose_slam_exception,
        risk_assessment,
        human_review_packet,
        retrieve_packing_exceptions,
    )
    from providers import ProviderRouter


class PackingExceptionState(TypedDict):
    sp00_id: str
    actual_weight_g: float
    expected_weight_g: float
    box_type: str
    items_manifest: List[str]
    hazmat_flag: bool
    exception_type: str
    observed_issue: str
    
    # State computed by nodes
    diagnosis: Optional[Dict[str, Any]]
    risk_evaluation: Optional[Dict[str, str]]
    human_review_required: bool
    review_packet: Optional[Dict[str, Any]]
    final_recommendation: Optional[str]


def diagnose_exception_node(state: PackingExceptionState) -> Dict[str, Any]:
    """Node 1: Compute weight variance, classify exception, and retrieve SOP."""
    diag = diagnose_slam_exception(
        actual_weight_g=state.get("actual_weight_g", 0.0),
        expected_weight_g=state.get("expected_weight_g", 0.0),
        hazmat_flag=state.get("hazmat_flag", False),
        exception_type=state.get("exception_type", "weight_discrepancy"),
    )
    return {"diagnosis": diag}


def evaluate_risk_node(state: PackingExceptionState) -> Dict[str, Any]:
    """Node 2: Evaluate operational & safety risk using risk_assessment tool."""
    issue_desc = f"{state.get('observed_issue', '')} Hazmat: {state.get('hazmat_flag', False)}"
    diag_risk = state.get("diagnosis", {}).get("risk", "low")
    
    risk_eval = risk_assessment(issue_desc)
    
    # High risk if hazmat is flagged, diagnostic risk is high, or tool risk is high
    is_high_risk = (
        state.get("hazmat_flag", False)
        or diag_risk == "high"
        or risk_eval.get("risk") == "high"
    )
    
    return {
        "risk_evaluation": risk_eval,
        "human_review_required": is_high_risk,
    }


def human_review_node(state: PackingExceptionState) -> Dict[str, Any]:
    """Node 3: Create a Human-in-the-Loop review packet for high-risk exceptions."""
    diag = state.get("diagnosis", {})
    action = diag.get("recommended_action", "Manual inspection required")
    evidence = (
        f"SP00: {state.get('sp00_id')} | Issue: {state.get('observed_issue')} | "
        f"Weight Delta: {diag.get('weight_delta_g')}g | SOP: {diag.get('sop_guidance')}"
    )
    
    packet = human_review_packet(
        proposed_action=action,
        evidence=evidence,
        risk="high",
    )
    return {"review_packet": packet}


def create_resolution_node(router: Optional[ProviderRouter] = None):
    """Node 4: Synthesize review-ready recommendation using LLM or ProviderRouter."""
    if router is None:
        router = ProviderRouter(verbose=False)

    def resolution_node(state: PackingExceptionState) -> Dict[str, Any]:
        diag = state.get("diagnosis", {})
        sp00 = state.get("sp00_id", "UNKNOWN")
        issue = state.get("observed_issue", "Packaging exception")
        sop = diag.get("sop_guidance", "Follow standard packing SOP.")
        action = diag.get("recommended_action", "Inspect and repack.")
        
        prompt = (
            f"You are the Amazon Fulfilment Centre SLAM Packing Exception Assistant.\n"
            f"Package ID: {sp00}\n"
            f"Observed Issue: {issue}\n"
            f"SOP Guidance: {sop}\n"
            f"Recommended Action: {action}\n"
            f"Human Review Required: {state.get('human_review_required', False)}\n\n"
            f"Draft a concise, review-ready operator directive (max 3 bullet points) for the SLAM problem solve operator."
        )

        try:
            llm_resp = router.chat([{"role": "user", "content": prompt}])
            summary_text = llm_resp.text
        except Exception as exc:
            summary_text = (
                f"OPERATOR DIRECTIVE for {sp00}:\n"
                f"- Issue: {issue}\n"
                f"- SOP Action: {sop}\n"
                f"- Primary Recommendation: {action}"
            )

        return {"final_recommendation": summary_text}

    return resolution_node


def route_next_step(state: PackingExceptionState) -> Literal["human_review", "resolution"]:
    """Conditional edge routing based on risk score."""
    if state.get("human_review_required", False):
        return "human_review"
    return "resolution"


def build_packing_exception_agent(router: Optional[ProviderRouter] = None):
    """Compile and return the LangGraph Packing Exception Assistant agent."""
    builder = StateGraph(PackingExceptionState)

    builder.add_node("diagnose", diagnose_exception_node)
    builder.add_node("evaluate_risk", evaluate_risk_node)
    builder.add_node("human_review", human_review_node)
    builder.add_node("resolution", create_resolution_node(router))

    builder.add_edge(START, "diagnose")
    builder.add_edge("diagnose", "evaluate_risk")
    
    builder.add_conditional_edges(
        "evaluate_risk",
        route_next_step,
        {
            "human_review": "human_review",
            "resolution": "resolution",
        },
    )
    
    builder.add_edge("human_review", "resolution")
    builder.add_edge("resolution", END)

    return builder.compile()
