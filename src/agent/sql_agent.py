"""LangGraph builder for the SQL agent."""

from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, StateGraph

from .sql_agent_fns import (
    ask_question,
    classify_complexity,
    generate_sql,
    generate_sql_candidate_decomposed,
    generate_sql_candidate_direct,
    route_after_llm,
    route_by_complexity,
    select_sql_candidate,
)
from .types import SQLAgentState


builder = StateGraph(SQLAgentState)
builder.add_node("classify_complexity", classify_complexity)
builder.add_node("generate_sql", generate_sql)
builder.add_node("generate_sql_candidate_direct", generate_sql_candidate_direct)
builder.add_node(
    "generate_sql_candidate_decomposed", generate_sql_candidate_decomposed
)
builder.add_node("select_sql_candidate", select_sql_candidate)
builder.add_node("ask_question", ask_question)
builder.add_edge(START, "classify_complexity")
builder.add_conditional_edges(
    "classify_complexity",
    route_by_complexity,
    {
        "generate_sql": "generate_sql",
        "generate_sql_candidate_direct": "generate_sql_candidate_direct",
    },
)
builder.add_edge(
    "generate_sql_candidate_direct", "generate_sql_candidate_decomposed"
)
builder.add_edge("generate_sql_candidate_decomposed", "select_sql_candidate")
builder.add_conditional_edges(
    "generate_sql",
    route_after_llm,
    {"ask_question": "ask_question", END: END},
)
builder.add_conditional_edges(
    "select_sql_candidate",
    route_after_llm,
    {"ask_question": "ask_question", END: END},
)
builder.add_edge("ask_question", "classify_complexity")

agent = builder.compile(checkpointer=InMemorySaver())
