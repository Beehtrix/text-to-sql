# Agent Guidelines

## LangGraph control flow

For each pattern below, keep the negative and positive examples together. The positive examples show the preferred graph structure: meaningful stages are nodes, and independent work that should be visible in the graph runs in parallel as separate nodes.

### Pair 1: Complexity classification and simple/complex routing

**Negative:** hide classification and branching inside a generation node.

```python
def call_llm(state):
    complexity = classify(state["user_query"])

    if not complexity.is_complex:
        return {"sql_result": generate_sql(state["messages"])}

    first, second = generate_candidates(state["messages"])
    return {
        "sql_result": first,
        "sql_agreement": compare(first, second),
    }

builder.add_node("call_llm", call_llm)
```

**Positive:** make classification, routing, and generation explicit graph stages.

```python
builder.add_node("classify_complexity", classify_complexity)
builder.add_node("generate_sql", generate_sql)
builder.add_node("generate_sql_candidate_direct", generate_sql_candidate_direct)
builder.add_node(
    "generate_sql_candidate_decomposed", generate_sql_candidate_decomposed
)
builder.add_node("select_sql_candidate", select_sql_candidate)

builder.add_edge(START, "classify_complexity")
builder.add_conditional_edges(
    "classify_complexity",
    route_by_complexity,
    {
        "generate_sql": "generate_sql",
        "generate_complex_sql": [
            "generate_sql_candidate_direct",
            "generate_sql_candidate_decomposed",
        ],
    },
)
builder.add_edge(
    ["generate_sql_candidate_direct", "generate_sql_candidate_decomposed"],
    "select_sql_candidate",
)
```

### Pair 2: Parallel candidate generation

**Negative:** hide parallel candidate generation inside a `ThreadPoolExecutor` node.

```python
def generate_sql_candidates(state):
    with ThreadPoolExecutor(max_workers=2) as executor:
        futures = [
            executor.submit(_generate_sql, state["messages"], strategy)
            for strategy in SQL_GENERATION_STRATEGIES
        ]
        first, second = (future.result() for future in futures)

    return {"sql_candidates": [first.model_dump(), second.model_dump()]}

builder.add_node("generate_sql_candidates", generate_sql_candidates)
```

**Positive:** use one node per candidate, fan out to both nodes in the graph, and join before selection.

```python
def generate_sql_candidate_direct(state):
    result = _generate_sql(state["messages"], SQL_GENERATION_STRATEGIES[0])
    return {"sql_candidate_direct": result.model_dump()}


def generate_sql_candidate_decomposed(state):
    result = _generate_sql(state["messages"], SQL_GENERATION_STRATEGIES[1])
    return {"sql_candidate_decomposed": result.model_dump()}


builder.add_node("generate_sql_candidate_direct", generate_sql_candidate_direct)
builder.add_node(
    "generate_sql_candidate_decomposed", generate_sql_candidate_decomposed
)
builder.add_node("select_sql_candidate", select_sql_candidate)
builder.add_conditional_edges(
    "classify_complexity",
    route_by_complexity,
    {
        "generate_sql": "generate_sql",
        "generate_complex_sql": [
            "generate_sql_candidate_direct",
            "generate_sql_candidate_decomposed",
        ],
    },
)
builder.add_edge(
    ["generate_sql_candidate_direct", "generate_sql_candidate_decomposed"],
    "select_sql_candidate",
)
```

Pass intermediate values through graph state. Use graph parallelism when the independent tasks and their join should be visible in the control flow.

### Pair 3: Separate graph functions from builder statements

**Negative:** keep node/helper function implementations and graph construction in one module.

```python
# sql_agent.py
def classify_complexity(state):
    ...


def generate_sql(state):
    ...


builder = StateGraph(SQLAgentState)
builder.add_node("classify_complexity", classify_complexity)
builder.add_node("generate_sql", generate_sql)
...
agent = builder.compile(checkpointer=InMemorySaver())
```

**Positive:** put node, routing, and helper function implementations in a functions module, and keep graph construction in a separate builder module. Import the functions into the builder and compile the graph there.

```python
# sql_agent_fns.py
def classify_complexity(state):
    ...


def generate_sql(state):
    ...


# sql_agent.py
from .sql_agent_fns import classify_complexity, generate_sql

builder = StateGraph(SQLAgentState)
builder.add_node("classify_complexity", classify_complexity)
builder.add_node("generate_sql", generate_sql)
...
agent = builder.compile(checkpointer=InMemorySaver())
```

For LangGraph agents, keep node/routing/helper implementations in `<agent>_fns.py` and builder statements plus the compiled graph in `<agent>.py`. Preserve the existing public import path for the compiled agent.
