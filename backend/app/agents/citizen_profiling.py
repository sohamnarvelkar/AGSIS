"""
AGSIS - Agent 1: Citizen Profiling Agent
Validates citizen profiles, identifies missing fields, produces structured output.
"""
import logging
from typing import Optional, List
from datetime import datetime, timezone
from pydantic import BaseModel, Field
from langsmith import traceable

from app.graph.state import AGSISWorkflowState, CitizenProfileState
from app.core.llm import invoke_structured_llm, redact_profile_for_logging

logger = logging.getLogger("agsis.agents.profiling")


class ProfilingLLMOutput(BaseModel):
    """Structured LLM output for Citizen Profiling Agent."""
    goal_categories: List[str] = Field(default_factory=list, description="Relevant scheme categories inferred from user goal")
    follow_up_questions: List[str] = Field(default_factory=list, description="Clear follow-up questions in user's language")
    confidence_notes: List[str] = Field(default_factory=list, description="Notes about profile completeness or ambiguities")

REQUIRED_FIELDS = ["state", "age", "occupation"]
IMPORTANT_FIELDS = ["district", "annual_income", "education_level", "primary_goal"]

INCOME_RANGES = {
    "below_50k": (0, 50000),
    "50k_1l": (50000, 100000),
    "1l_1.5l": (100000, 150000),
    "1.5l_2.5l": (150000, 250000),
    "2.5l_5l": (250000, 500000),
    "5l_10l": (500000, 1000000),
    "above_10l": (1000000, float("inf")),
}

VALID_OCCUPATIONS = {
    "student", "farmer", "self_employed", "salaried",
    "unemployed", "senior_citizen", "other"
}

VALID_EDUCATION_LEVELS = {
    "no_formal", "primary", "secondary", "higher_secondary",
    "undergraduate", "postgraduate", "doctorate", "vocational"
}

INDIAN_STATES = {
    "andhra_pradesh", "arunachal_pradesh", "assam", "bihar", "chhattisgarh",
    "goa", "gujarat", "haryana", "himachal_pradesh", "jharkhand", "karnataka",
    "kerala", "madhya_pradesh", "maharashtra", "manipur", "meghalaya",
    "mizoram", "nagaland", "odisha", "punjab", "rajasthan", "sikkim",
    "tamil_nadu", "telangana", "tripura", "uttar_pradesh", "uttarakhand",
    "west_bengal", "delhi", "jammu_kashmir", "ladakh", "puducherry",
    "chandigarh", "other"
}


def normalize_profile(raw_profile: dict) -> CitizenProfileState:
    """Normalize and clean raw profile data."""
    profile = {}

    # State normalization
    state = raw_profile.get("state", "")
    if state:
        normalized_state = state.lower().replace(" ", "_")
        profile["state"] = normalized_state if normalized_state in INDIAN_STATES else state.lower()

    # District
    if raw_profile.get("district"):
        profile["district"] = str(raw_profile["district"]).strip().lower()

    # Age
    age = raw_profile.get("age")
    if age is not None:
        try:
            age_int = int(age)
            if 1 <= age_int <= 120:
                profile["age"] = age_int
        except (ValueError, TypeError):
            pass

    # Gender
    if raw_profile.get("gender"):
        profile["gender"] = str(raw_profile["gender"]).lower()

    # Occupation
    occupation = raw_profile.get("occupation", "")
    if occupation:
        normalized_occ = occupation.lower().replace(" ", "_").replace("-", "_")
        profile["occupation"] = normalized_occ if normalized_occ in VALID_OCCUPATIONS else "other"

    # Income
    annual_income = raw_profile.get("annual_income")
    income_range = raw_profile.get("income_range")
    if annual_income is not None:
        try:
            profile["annual_income"] = float(annual_income)
        except (ValueError, TypeError):
            pass
    if income_range:
        profile["income_range"] = str(income_range)
        # Derive annual_income from range if not set
        if "annual_income" not in profile and income_range in INCOME_RANGES:
            lo, hi = INCOME_RANGES[income_range]
            profile["annual_income"] = (lo + min(hi, lo * 2)) / 2

    # Education
    edu = raw_profile.get("education_level", "")
    if edu:
        normalized_edu = edu.lower().replace(" ", "_").replace("-", "_")
        profile["education_level"] = normalized_edu if normalized_edu in VALID_EDUCATION_LEVELS else edu.lower()

    # Caste category
    if raw_profile.get("caste_category"):
        profile["caste_category"] = str(raw_profile["caste_category"]).upper()

    # Boolean fields
    for bool_field in ["is_bpl", "is_differently_abled", "has_dependents", "is_single_parent"]:
        val = raw_profile.get(bool_field)
        if val is not None:
            if isinstance(val, bool):
                profile[bool_field] = val
            elif isinstance(val, str):
                profile[bool_field] = val.lower() in ("true", "yes", "1", "haan", "ha")

    # Family size
    family_size = raw_profile.get("family_size")
    if family_size is not None:
        try:
            fs = int(family_size)
            if 1 <= fs <= 50:
                profile["family_size"] = fs
        except (ValueError, TypeError):
            pass

    # Goal
    if raw_profile.get("primary_goal"):
        profile["primary_goal"] = str(raw_profile["primary_goal"]).strip()[:500]

    # Additional context
    if raw_profile.get("additional_context") and isinstance(raw_profile["additional_context"], dict):
        profile["additional_context"] = raw_profile["additional_context"]

    return profile


def identify_missing_fields(profile: CitizenProfileState) -> list:
    """Identify required and important missing fields."""
    missing = []
    for field in REQUIRED_FIELDS:
        if not profile.get(field):
            missing.append(field)
    for field in IMPORTANT_FIELDS:
        if not profile.get(field):
            missing.append(f"{field} (recommended)")
    return missing


def validate_profile(profile: CitizenProfileState) -> list:
    """Return list of validation errors."""
    errors = []

    if profile.get("age") and profile.get("occupation") == "senior_citizen":
        if profile["age"] < 60:
            errors.append(
                "Age is below 60 but occupation is listed as 'senior_citizen'. "
                "Many senior citizen schemes require age >= 60."
            )

    if profile.get("annual_income") and profile.get("is_bpl") is True:
        if profile["annual_income"] > 150000:
            errors.append(
                "Annual income exceeds typical BPL threshold (₹1,50,000) "
                "but 'is_bpl' is marked as true. Please verify."
            )

    if profile.get("occupation") == "student" and profile.get("age"):
        if profile["age"] > 60:
            errors.append(
                "Occupation is 'student' but age is above 60. "
                "Please confirm this is correct."
            )

    return errors


def calculate_completion(profile: CitizenProfileState) -> float:
    """Calculate profile completion percentage."""
    all_fields = REQUIRED_FIELDS + IMPORTANT_FIELDS + [
        "gender", "caste_category", "is_bpl", "family_size"
    ]
    filled = sum(1 for f in all_fields if profile.get(f) is not None)
    return round((filled / len(all_fields)) * 100, 1)


def generate_follow_up_questions(missing_fields: list, profile: CitizenProfileState) -> list:
    """Generate targeted follow-up questions for missing information."""
    questions = []
    for field in missing_fields:
        clean_field = field.replace(" (recommended)", "")
        if clean_field == "state":
            questions.append("Which state are you currently living in?")
        elif clean_field == "age":
            questions.append("What is your age?")
        elif clean_field == "occupation":
            questions.append(
                "What is your current occupation? "
                "(Student / Farmer / Self-employed / Salaried / Unemployed / Senior Citizen)"
            )
        elif clean_field == "annual_income":
            questions.append(
                "What is the approximate annual household income? "
                "(e.g., Below ₹50,000 / ₹50,000–1,00,000 / ₹1,00,000–1,50,000)"
            )
        elif clean_field == "education_level":
            questions.append(
                "What is your highest education level? "
                "(Primary / Secondary / Higher Secondary / Undergraduate / Postgraduate)"
            )
        elif clean_field == "primary_goal":
            questions.append(
                "What assistance are you looking for? "
                "(e.g., scholarship, agricultural support, health insurance, housing)"
            )
        elif clean_field == "district":
            if profile.get("state"):
                questions.append(f"Which district of {profile['state'].replace('_', ' ').title()} are you from?")
            else:
                questions.append("Which district are you from?")
    return questions


@traceable(name="CitizenProfilingAgent", run_type="chain")
def run_citizen_profiling_agent(state: AGSISWorkflowState) -> AGSISWorkflowState:
    """
    Agent 1: Citizen Profiling Agent
    Normalizes, validates and assesses the citizen profile.
    """
    agent_start = datetime.now(timezone.utc)
    logger.info(f"[CitizenProfilingAgent] Starting for session {state.get('session_id')}")

    # Initialize agent statuses if needed
    statuses = list(state.get("agent_statuses", []))
    statuses.append({
        "agent_name": "CitizenProfilingAgent",
        "status": "running",
        "started_at": agent_start.isoformat(),
        "completed_at": None,
        "output_summary": None,
        "execution_time_ms": None,
        "error": None,
    })

    try:
        raw_profile = state.get("citizen_profile", {}) or {}
        profile = normalize_profile(raw_profile)
        missing_fields = identify_missing_fields(profile)
        validation_errors = validate_profile(profile)
        completion = calculate_completion(profile)
        confidence_notes = []

        # Note income derivation
        if profile.get("income_range") and not state.get("citizen_profile", {}).get("annual_income"):
            confidence_notes.append(
                f"Annual income estimated from range '{profile.get('income_range')}'. "
                "Eligibility checks use this estimate."
            )

        follow_up_questions = []
        required_missing = [f for f in missing_fields if "(recommended)" not in f]
        if required_missing:
            follow_up_questions = generate_follow_up_questions(required_missing[:3], profile)

        # LLM enrichment: interpret goal categories & refine follow-up questions in user language
        from app.core.config import settings as _cfg
        llm_out = None if _cfg.WORKFLOW_FAST_MODE else invoke_structured_llm(
            schema=ProfilingLLMOutput,
            system_prompt=(
                "You are the Citizen Profiling Agent for AGSIS. "
                "Analyze the normalized citizen profile (redacted) and missing fields. "
                "Do NOT assume or invent missing values. "
                f"Respond in language '{state.get('language', 'en')}'."
            ),
            user_prompt=(
                f"Profile: {redact_profile_for_logging(profile)}\n"
                f"Missing required fields: {required_missing}\n"
                f"Validation errors: {validation_errors}"
            ),
        )
        if llm_out:
            if required_missing and llm_out.follow_up_questions:
                follow_up_questions = llm_out.follow_up_questions[:3]
            if llm_out.confidence_notes:
                confidence_notes.extend(llm_out.confidence_notes[:2])

        agent_end = datetime.now(timezone.utc)
        exec_ms = int((agent_end - agent_start).total_seconds() * 1000)

        statuses[-1].update({
            "status": "completed",
            "completed_at": agent_end.isoformat(),
            "output_summary": (
                f"Profile normalized. Completion: {completion}%. "
                f"Missing required: {required_missing}. "
                f"Validation errors: {len(validation_errors)}."
            ),
            "execution_time_ms": exec_ms,
        })

        logger.info(
            f"[CitizenProfilingAgent] Completed. Completion={completion}%, "
            f"Missing={required_missing}, Errors={validation_errors}"
        )

        return {
            **state,
            "citizen_profile": profile,
            "missing_fields": missing_fields,
            "validation_errors": validation_errors,
            "profile_confidence_notes": confidence_notes,
            "profile_complete": len(required_missing) == 0,
            "follow_up_questions": follow_up_questions,
            "follow_up_count": state.get("follow_up_count", 0),
            "current_agent": "CitizenProfilingAgent",
            "agent_statuses": statuses,
        }

    except Exception as e:
        logger.error(f"[CitizenProfilingAgent] Error: {e}", exc_info=True)
        statuses[-1].update({
            "status": "error",
            "error": str(e),
            "completed_at": datetime.now(timezone.utc).isoformat(),
        })
        return {
            **state,
            "errors": state.get("errors", []) + [f"CitizenProfilingAgent failed: {str(e)}"],
            "agent_statuses": statuses,
        }
