"""
AGSIS - Agent 2: Scheme Discovery Agent
Performs hybrid retrieval (metadata filter + semantic search) from ChromaDB.
"""
import logging
from typing import Optional, List
from datetime import datetime, timezone
from pydantic import BaseModel, Field
from langsmith import traceable

from app.graph.state import AGSISWorkflowState, CandidateScheme
from app.core.config import settings
from app.core.llm import invoke_structured_llm, redact_profile_for_logging

logger = logging.getLogger("agsis.agents.discovery")


class SchemeRelevanceItem(BaseModel):
    scheme_id: str
    relevance_reason: str


class DiscoveryLLMOutput(BaseModel):
    """Structured LLM output for Scheme Discovery Agent."""
    ranked_reasons: List[SchemeRelevanceItem] = Field(default_factory=list)


def _build_metadata_filter(profile: dict) -> dict:
    """Build ChromaDB metadata filter from citizen profile."""
    conditions = []

    # State filter: include central schemes + state-specific ones
    state = profile.get("state")
    if state:
        conditions.append({
            "$or": [
                {"jurisdiction": {"$eq": "central"}},
                {"applicable_state": {"$eq": state}},
                {"applicable_state": {"$eq": "all"}},
            ]
        })

    # Occupation-based category hints
    occupation = profile.get("occupation", "")
    category_map = {
        "student": ["education", "skill_development", "financial_assistance"],
        "farmer": ["agriculture", "financial_assistance", "social_security"],
        "senior_citizen": ["social_security", "healthcare", "financial_assistance"],
        "unemployed": ["employment", "skill_development", "financial_assistance"],
        "self_employed": ["financial_assistance", "skill_development", "employment"],
        "salaried": ["housing", "financial_assistance", "social_security"],
    }
    # (category filter is advisory, not mandatory – we don't restrict discovery)

    if conditions:
        return {"$and": conditions} if len(conditions) > 1 else conditions[0]
    return {}


def _build_discovery_query(profile: dict) -> str:
    """Build natural language query for semantic search."""
    parts = []

    goal = profile.get("primary_goal", "")
    if goal:
        parts.append(goal)

    occupation = profile.get("occupation", "")
    if occupation:
        parts.append(f"{occupation.replace('_', ' ')} welfare schemes")

    state = profile.get("state", "")
    if state:
        parts.append(f"{state.replace('_', ' ')} government schemes")

    income = profile.get("annual_income")
    if income is not None and income < 150000:
        parts.append("low income financial assistance")

    edu = profile.get("education_level", "")
    if edu in ("undergraduate", "higher_secondary", "secondary"):
        parts.append("scholarship education support")

    if profile.get("is_bpl"):
        parts.append("BPL below poverty line scheme")

    if profile.get("is_differently_abled"):
        parts.append("disability welfare scheme Divyangjan")

    gender = profile.get("gender", "")
    if gender == "female":
        parts.append("women empowerment scheme")

    if not parts:
        parts.append("Indian government welfare scheme assistance")

    return " | ".join(parts)


def _fallback_scheme_discovery(profile: dict) -> List[CandidateScheme]:
    """
    Fallback when ChromaDB/LLM is unavailable.
    Returns schemes from the built-in seed database based on profile rules.
    """
    from app.services.scheme_seed import SEED_SCHEMES

    occupation = profile.get("occupation", "")
    state = profile.get("state", "")
    income = profile.get("annual_income")
    age = profile.get("age")
    edu = profile.get("education_level", "")
    gender = profile.get("gender", "")
    is_bpl = profile.get("is_bpl", False)

    results = []
    for scheme in SEED_SCHEMES:
        score = 0.0
        evidence = []

        # Category match
        targets = scheme.get("target_beneficiaries", [])
        if occupation and any(occupation in t.lower() for t in targets):
            score += 0.4
            evidence.append(f"Matches target beneficiary: {occupation}")

        # State match
        s_state = scheme.get("applicable_state", "")
        if s_state in ("", "all", "central") or (state and state in s_state.lower()):
            score += 0.2
            evidence.append("Applicable to your state")

        # Income match
        rules = scheme.get("eligibility_rules", {})
        max_income = rules.get("max_annual_income")
        if max_income and income is not None:
            if income <= max_income:
                score += 0.2
                evidence.append(f"Income within limit (≤ ₹{max_income:,.0f})")
        elif max_income is None:
            score += 0.1  # no income restriction

        # Education match
        min_edu = rules.get("min_education")
        edu_order = [
            "no_formal", "primary", "secondary", "higher_secondary",
            "undergraduate", "postgraduate", "doctorate", "vocational"
        ]
        if min_edu and edu:
            if edu_order.index(edu) >= edu_order.index(min_edu) if edu in edu_order and min_edu in edu_order else True:
                score += 0.1
                evidence.append(f"Education requirement met")

        # BPL / category
        if is_bpl and rules.get("requires_bpl"):
            score += 0.2
            evidence.append("BPL status matches requirement")

        # Gender
        required_gender = rules.get("gender")
        if required_gender and gender:
            if required_gender.lower() == gender.lower():
                score += 0.15
                evidence.append(f"Gender requirement matches ({required_gender})")

        if score > 0.1:
            results.append({
                "scheme_id": scheme["id"],
                "scheme_name": scheme["scheme_name"],
                "relevance_score": min(score, 1.0),
                "category": scheme.get("category", "other"),
                "retrieved_evidence": evidence,
                "source_references": [scheme.get("official_source_url", "")],
            })

    # Sort by relevance score
    results.sort(key=lambda x: x["relevance_score"], reverse=True)
    return results[:8]


def _chroma_discovery(profile: dict, top_k: int = 12) -> List[CandidateScheme]:
    """Perform semantic + metadata retrieval from ChromaDB."""
    try:
        import chromadb
        from chromadb.config import Settings as ChromaSettings
        client = chromadb.PersistentClient(
            path=settings.chroma_path,
            settings=ChromaSettings(anonymized_telemetry=False),
        )
        collection = client.get_collection(settings.CHROMA_COLLECTION_NAME)
        count = collection.count()
        if count == 0:
            return []

        query_text = _build_discovery_query(profile)
        where_filter = _build_metadata_filter(profile)

        kwargs = {
            "query_texts": [query_text],
            "n_results": min(top_k, count),
            "include": ["documents", "metadatas", "distances"],
        }
        if where_filter:
            kwargs["where"] = where_filter

        results = collection.query(**kwargs)

        by_scheme = {}
        docs = results.get("documents", [[]])[0]
        metas = results.get("metadatas", [[]])[0]
        distances = results.get("distances", [[]])[0]

        for doc, meta, dist in zip(docs, metas, distances):
            # Convert distance to relevance score (L2/cosine distance)
            relevance = max(0.0, 1.0 - (dist / 2.0))
            if relevance < 0.15:
                continue
            sid = meta.get("scheme_id", "")
            if not sid:
                continue
            if sid not in by_scheme:
                by_scheme[sid] = {
                    "scheme_id": sid,
                    "scheme_name": meta.get("scheme_name", "Unknown"),
                    "relevance_score": round(relevance, 3),
                    "category": meta.get("category", "other"),
                    "retrieved_evidence": [doc[:300]],
                    "source_references": [meta.get("source_url", "")],
                }
            else:
                existing = by_scheme[sid]
                if relevance > existing["relevance_score"]:
                    existing["relevance_score"] = round(relevance, 3)
                if len(existing["retrieved_evidence"]) < 3:
                    existing["retrieved_evidence"].append(doc[:300])

        candidates = list(by_scheme.values())
        candidates.sort(key=lambda x: x["relevance_score"], reverse=True)
        return candidates[:8]

    except Exception as e:
        logger.warning(f"[SchemeDiscoveryAgent] ChromaDB unavailable: {e}. Using fallback.")
        return []


@traceable(name="SchemeDiscoveryAgent", run_type="chain")
def run_scheme_discovery_agent(state: AGSISWorkflowState) -> AGSISWorkflowState:
    """
    Agent 2: Scheme Discovery Agent
    Discovers relevant schemes using hybrid retrieval.
    """
    agent_start = datetime.now(timezone.utc)
    logger.info(f"[SchemeDiscoveryAgent] Starting for session {state.get('session_id')}")

    statuses = list(state.get("agent_statuses", []))
    statuses.append({
        "agent_name": "SchemeDiscoveryAgent",
        "status": "running",
        "started_at": agent_start.isoformat(),
        "completed_at": None,
        "output_summary": None,
        "execution_time_ms": None,
        "error": None,
    })

    try:
        profile = state.get("citizen_profile", {})
        query = _build_discovery_query(profile)

        # Try ChromaDB first, fallback to seed data
        candidates = _chroma_discovery(profile)

        if not candidates:
            candidates = _fallback_scheme_discovery(profile)
            logger.info(f"[SchemeDiscoveryAgent] Using fallback discovery. Found {len(candidates)} schemes.")
        else:
            logger.info(f"[SchemeDiscoveryAgent] ChromaDB found {len(candidates)} schemes.")

        # LLM enrichment: attach concise relevance reasons strictly for retrieved schemes
        if candidates:
            llm_out = invoke_structured_llm(
                schema=DiscoveryLLMOutput,
                system_prompt=(
                    "You are the Scheme Discovery Agent for AGSIS. "
                    "Given a citizen profile and retrieved schemes from ChromaDB, provide a 1-sentence "
                    "relevance reason for each scheme_id. NEVER invent new scheme_ids."
                ),
                user_prompt=(
                    f"Profile: {redact_profile_for_logging(profile)}\n"
                    f"Retrieved schemes: {[{'scheme_id': c['scheme_id'], 'scheme_name': c['scheme_name'], 'category': c['category']} for c in candidates]}"
                ),
            )
            if llm_out and llm_out.ranked_reasons:
                reason_map = {item.scheme_id: item.relevance_reason for item in llm_out.ranked_reasons}
                for c in candidates:
                    if c["scheme_id"] in reason_map:
                        c["retrieved_evidence"].insert(0, reason_map[c["scheme_id"]])

        agent_end = datetime.now(timezone.utc)
        exec_ms = int((agent_end - agent_start).total_seconds() * 1000)

        statuses[-1].update({
            "status": "completed",
            "completed_at": agent_end.isoformat(),
            "output_summary": f"Discovered {len(candidates)} candidate schemes for profile.",
            "execution_time_ms": exec_ms,
        })

        return {
            **state,
            "candidate_schemes": candidates,
            "discovery_query": query,
            "total_schemes_searched": len(candidates),
            "current_agent": "SchemeDiscoveryAgent",
            "agent_statuses": statuses,
        }

    except Exception as e:
        logger.error(f"[SchemeDiscoveryAgent] Error: {e}", exc_info=True)
        statuses[-1].update({
            "status": "error",
            "error": str(e),
            "completed_at": datetime.now(timezone.utc).isoformat(),
        })
        return {
            **state,
            "errors": state.get("errors", []) + [f"SchemeDiscoveryAgent failed: {str(e)}"],
            "agent_statuses": statuses,
            "candidate_schemes": state.get("candidate_schemes", []),
        }
