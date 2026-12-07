"""Node and routing functions for the SQL LangGraph agent."""

from langchain_core.messages import AIMessage, HumanMessage
from langgraph.graph import END
from langgraph.types import interrupt
import sqlparse

from .llm import get_llm
from .prompts import COMPLEXITY_PROMPT, SQL_GENERATION_STRATEGIES
from .types import SQLAgentState, SQLResult, QueryComplexity


def _generate_sql(messages: list, strategy: str | None = None) -> SQLResult:
    structured_llm = get_llm().with_structured_output(
        SQLResult,
        method="function_calling",
    )
    prompt = messages
    if strategy:
        prompt = [{"role": "system", "content": strategy}, *messages]
    return structured_llm.invoke(prompt)


def _sql_matches(sql_a: str, sql_b: str) -> bool:
    """Compare generated SQL while ignoring formatting and keyword casing."""

    def normalize(sql: str) -> str:
        formatted = sqlparse.format(
            sql,
            strip_comments=True,
            keyword_case="upper",
            identifier_case="lower",
            function_case="lower",
            strip_whitespace=True,
            use_space_around_operators=True,
        )
        return " ".join(formatted.split()).rstrip(";").strip()

    return normalize(sql_a) == normalize(sql_b)


def classify_complexity(state: SQLAgentState) -> dict:
    classifier = get_llm().with_structured_output(
        QueryComplexity,
        method="function_calling",
    )
    complexity = classifier.invoke(
        [
            {"role": "system", "content": COMPLEXITY_PROMPT},
            {"role": "user", "content": state["user_query"]},
        ]
    )
    return {"is_complex": complexity.is_complex}


def route_by_complexity(state: SQLAgentState) -> str:
    if state["is_complex"]:
        return "generate_sql_candidate_direct"
    return "generate_sql"


def generate_sql(state: SQLAgentState) -> dict:
    result = _generate_sql(state["messages"])
    return {
        "sql_result": result.model_dump(),
        "sql_agreement": None,
    }


def generate_sql_candidate_direct(state: SQLAgentState) -> dict:
    result = _generate_sql(state["messages"], SQL_GENERATION_STRATEGIES[0])
    return {"sql_candidate_direct": result.model_dump()}


def generate_sql_candidate_decomposed(state: SQLAgentState) -> dict:
    result = _generate_sql(state["messages"], SQL_GENERATION_STRATEGIES[1])
    return {"sql_candidate_decomposed": result.model_dump()}


def select_sql_candidate(state: SQLAgentState) -> dict:
    first = SQLResult.model_validate(state["sql_candidate_direct"])
    second = SQLResult.model_validate(state["sql_candidate_decomposed"])
    agreement = (
        None
        if first.clarification_question
        else float(_sql_matches(first.sql_query, second.sql_query))
    )
    return {
        "sql_result": first.model_dump(),
        "sql_agreement": agreement,
    }


def ask_question(state: SQLAgentState) -> dict:
    question = state["sql_result"].get("clarification_question")
    answer = interrupt(question)
    if not isinstance(answer, str) or not answer.strip():
        raise ValueError("Please answer the clarification question")
    return {
        "messages": [
            AIMessage(content=question),
            HumanMessage(content=answer.strip()),
        ]
    }


def route_after_llm(state: SQLAgentState) -> str:
    return (
        "ask_question"
        if state["sql_result"].get("clarification_question")
        else END
    )
