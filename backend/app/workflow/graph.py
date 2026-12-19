from typing import TypedDict
from uuid import UUID

from langgraph.graph import END, START, StateGraph

from app.schemas.contracts import CaseReport, Citation, QueryIntel, RiskResult
from app.services.assignment.matcher import recommend_ca
from app.services.query_intel.extractor import analyse_query
from app.services.retrieval.search import retrieve
from app.services.risk.scorer import score_case


class CaseState(TypedDict, total=False):
    query_text: str
    intel: QueryIntel
    citations: list[Citation]
    answer: str
    risk: RiskResult
    recommended_ca_id: int | None


def n_query_intel(state: CaseState):
    return {"intel": analyse_query(state["query_text"])}


def n_retrieve(state: CaseState):
    return {"citations": retrieve(state["query_text"])}


def n_draft_answer(state: CaseState):
    # STUB: later this calls the LLM with the retrieved citations as context
    intel = state["intel"]
    return {"answer": f"(stub) This looks like a {intel.category} query, section {intel.section}."}


def n_guardrail(state: CaseState):
    # Rule: no sources means no answer. Route to a human CA instead.
    if not state.get("citations"):
        return {"answer": "Insufficient information to answer. Routed to a CA for review."}
    return {}


def n_risk(state: CaseState):
    return {"risk": score_case(state["intel"])}


def n_assign(state: CaseState):
    return {"recommended_ca_id": recommend_ca(state["intel"], state["risk"])}


def build_graph():
    g = StateGraph(CaseState)
    g.add_node("query_intel", n_query_intel)
    g.add_node("retrieve", n_retrieve)
    g.add_node("draft_answer", n_draft_answer)
    g.add_node("guardrail", n_guardrail)
    g.add_node("risk", n_risk)
    g.add_node("assign", n_assign)

    g.add_edge(START, "query_intel")
    g.add_edge("query_intel", "retrieve")
    g.add_edge("retrieve", "draft_answer")
    g.add_edge("draft_answer", "guardrail")
    g.add_edge("guardrail", "risk")
    g.add_edge("risk", "assign")
    g.add_edge("assign", END)
    return g.compile()


graph = build_graph()


def run_workflow(case_id: UUID, query_text: str) -> tuple[CaseReport, QueryIntel]:
    state = graph.invoke({"query_text": query_text})
    report = CaseReport(
        case_id=case_id,
        answer=state["answer"],
        citations=state["citations"],
        risk=state["risk"],
        recommended_ca_id=state["recommended_ca_id"],
        needs_human_review=True,
    )
    return report, state["intel"]