# ============================================================
# eco_agents.py — Multi-Agent Workflow (Worksheet 2)
# ============================================================

import sys
import os

# Allow imports of wf_utils and eco_env when run from repo root
sys.path.append(os.path.abspath("open/src"))

from typing_extensions import TypedDict
from typing import List, Dict, Tuple, Any

from pydantic import BaseModel, Field
from langgraph.graph import StateGraph, START, END
from langchain_google_genai import ChatGoogleGenerativeAI

from wf_utils import get_format, print_panel, save_png, console, load_config
from eco_env import EcoEnvironment
from eco_anim import generate_cleanup_gif, generate_combined_cleanup_gif


# ============================================================
# Load configuration & LLM
# ============================================================

config = load_config("eco_config.yaml")

os.environ["GOOGLE_API_KEY"] = config["api"]["api_key"]
llm = ChatGoogleGenerativeAI(model=config["api"]["model"])

# ============================================================
# State Definition
# ============================================================

class EcoState(TypedDict, total=False):
    task: str

    # Main 10×10 room
    main_grid: list
    polluted_main: list
    findings_main: str

    # Winner 5×5 room
    room_grid: list
    polluted_room: list
    winner_room_plan: str

    # Planner outputs
    plan_A: str
    plan_B: str
    order_A: list
    order_B: list

    # Coordinator outputs
    winner: str
    decision: str
    coordinator_table: str
    coordinator_rationale: str
    attempts: int


MAX_ATTEMPTS = 1   # keep behaviour predictable


# ============================================================
# Agent 1 — Scout
# ============================================================

def scout_agent(state: EcoState):
    fmt = get_format(config, "scout")

    env = EcoEnvironment(size=10, pollution_rate=0.4)
    env.display()

    polluted = env.get_polluted_areas()
    emoji_grid = env.grid_as_emojis()

    grid_txt = "\n".join(" ".join(r) for r in emoji_grid)

    findings = (
        "Eco-Rescue Mission — Main 10×10 Room\n"
        "Scout performs row-major scanning.\n\n"
        f"{grid_txt}\n\n"
        f"Detected {len(polluted)} polluted tiles."
    )

    print_panel(findings, config, "scout")

    return {
        "main_grid": emoji_grid,
        "polluted_main": polluted,
        "findings_main": findings,
        "attempts": 0,
    }


# ============================================================
# Shared Helpers
# ============================================================

def _format_table(order: List[Dict[str, Any]], label: str) -> str:
    lines = ["| Step | Coord | " + label + " |", "|---|---|---|"]
    for i, item in enumerate(order, start=1):
        x, y = item["coord"]
        d = item["distance"]
        lines.append(f"| {i} | ({x}, {y}) | {d} |")
    return "\n".join(lines)


def _greedy_manhattan_order(cells: List[Tuple[int, int]], start: Tuple[int, int]):
    if not cells:
        return []
    remaining = cells.copy()
    cur = start
    order = []
    while remaining:
        nxt = min(remaining, key=lambda c: abs(c[0] - cur[0]) + abs(c[1] - cur[1]))
        dist = abs(nxt[0] - cur[0]) + abs(nxt[1] - cur[1])
        order.append({"coord": nxt, "distance": dist})
        remaining.remove(nxt)
        cur = nxt
    return order


def _greedy_euclidean_order(cells: List[Tuple[int, int]], start: Tuple[int, int]):
    if not cells:
        return []
    remaining = cells.copy()
    cur = start
    order = []
    while remaining:
        nxt = min(remaining, key=lambda c: ((c[0] - cur[0])**2 + (c[1] - cur[1])**2)**0.5)
        dist = ((nxt[0] - cur[0])**2 + (nxt[1] - cur[1])**2)**0.5
        order.append({"coord": nxt, "distance": round(dist, 2)})
        remaining.remove(nxt)
        cur = nxt
    return order


# ============================================================
# Cleaner A — Manhattan (Left Half)
# ============================================================

def cleaner_agent_A(state: EcoState):
    grid = state["main_grid"]
    polluted = state["polluted_main"]

    region = [(p["x"], p["y"]) for p in polluted if p["x"] < 5]

    if not region:
        exp = "Cleaner A — Manhattan\n\nNo polluted tiles in left region."
        print_panel(exp, config, "cleaner_A", use_markdown=True)
        return {"plan_A": exp, "order_A": []}

    start = (0, 0)
    order_A = _greedy_manhattan_order(region, start)
    table_md = _format_table(order_A, "Manhattan distance")

    exp = f"""
Cleaner A — Greedy Manhattan

• Region: x = 0–4  
• Start = (0, 0)  
• Chooses nearest polluted tile each step  

Order:

{table_md}
"""

    print_panel(exp, config, "cleaner_A", use_markdown=True)
    return {"plan_A": exp, "order_A": order_A}


# ============================================================
# Cleaner B — Euclidean (Right Half)
# ============================================================

def cleaner_agent_B(state: EcoState):
    grid = state["main_grid"]
    polluted = state["polluted_main"]

    region = [(p["x"], p["y"]) for p in polluted if p["x"] >= 5]

    if not region:
        exp = "Cleaner B — Euclidean\n\nNo polluted tiles in right region."
        print_panel(exp, config, "cleaner_B", use_markdown=True)
        return {"plan_B": exp, "order_B": []}

    start = (9, 0)
    order_B = _greedy_euclidean_order(region, start)
    table_md = _format_table(order_B, "Euclidean distance")

    exp = f"""
Cleaner B — Greedy Euclidean

• Region: x = 5–9  
• Start = (9, 0)  
• Chooses tile with lowest Euclidean straight-line distance  

Order:

{table_md}
"""

    print_panel(exp, config, "cleaner_B", use_markdown=True)

    # Combined GIF after both plans exist
    if "order_A" in state and state["order_A"]:
        out = generate_combined_cleanup_gif(
            grid,
            state["order_A"],
            order_B,
            filename="eco_cleaners_combined.gif",
        )
        if out:
            console.print(f"\n🎞️ Combined Cleaner GIF saved: {out}\n", style="bold green")

    return {"plan_B": exp, "order_B": order_B}


# ============================================================
# Coordinator Agent
# ============================================================

class CoordinatorDecision(BaseModel):
    winner: str
    needs_retry_A: bool
    needs_retry_B: bool
    checklist_table: str
    rationale: str


coordinator_llm = llm.with_structured_output(CoordinatorDecision)


def coordinator_agent(state: EcoState):
    plan_A = state.get("plan_A", "")
    plan_B = state.get("plan_B", "")
    attempts = state.get("attempts", 0)

    prompt = f"""
Compare two cleaners:

--- Cleaner A ---
{plan_A}

--- Cleaner B ---
{plan_B}

Judge based on:
- Coverage
- Efficiency
- Movement realism
- Clarity

Return winner ('A' or 'B') and retry flags.
"""

    d = coordinator_llm.invoke(prompt)
    winner = "A" if "A" in d.winner.upper() else "B"

    attempts += 1

    if attempts > MAX_ATTEMPTS:
        label = "Done"
    else:
        if d.needs_retry_A and d.needs_retry_B:
            label = "Retry-Both"
        elif d.needs_retry_A:
            label = "Retry-A"
        elif d.needs_retry_B:
            label = "Retry-B"
        else:
            label = "Done"

    out = f"""
Coordinator Decision

Winner: **Cleaner {winner}**

Checklist:
{d.checklist_table}

Rationale:
{d.rationale}

Decision: **{label}** (attempt {attempts}/{MAX_ATTEMPTS})
"""

    print_panel(out, config, "coordinator", use_markdown=True)

    return {
        "winner": winner,
        "decision": label,
        "coordinator_table": d.checklist_table,
        "coordinator_rationale": d.rationale,
        "attempts": attempts,
    }


# ============================================================
# Winner Room — 5×5
# ============================================================

def winner_room_agent(state: EcoState):
    winner = state.get("winner", "A")

    env = EcoEnvironment(size=5, pollution_rate=0.4)
    env.display()

    polluted = env.get_polluted_areas()
    emoji_grid = env.grid_as_emojis()

    if not polluted:
        exp = f"Winner Room — Cleaner {winner}\n\nNo pollution."
        print_panel(exp, config, "winner_room", use_markdown=True)
        return {"room_grid": emoji_grid, "polluted_room": [], "winner_room_plan": exp}

    coords = [(p["x"], p["y"]) for p in polluted]
    if winner == "B":
        order = _greedy_euclidean_order(coords, start=coords[0])
        label = "Euclidean distance"
    else:
        order = _greedy_manhattan_order(coords, start=coords[0])
        label = "Manhattan distance"

    table_md = _format_table(order, label)

    exp = f"""
Winner Room Cleanup — Cleaner {winner}

Cleanup order:

{table_md}
"""
    print_panel(exp, config, "winner_room", use_markdown=True)

    gif = generate_cleanup_gif(emoji_grid, order, filename="eco_winner_room.gif")
    if gif:
        console.print(f"\n🎞️ Winner Room GIF saved: {gif}\n", style="bold green")

    return {"room_grid": emoji_grid, "polluted_room": polluted, "winner_room_plan": exp}


# ============================================================
# Routing Logic
# ============================================================

def route_from_coordinator(state: EcoState):
    d = state.get("decision", "Done")
    if d == "Retry-A":
        return "retry_A"
    if d == "Retry-B":
        return "retry_B"
    if d == "Retry-Both":
        return "retry_both"
    return "stop"


# ============================================================
# Build Workflow
# ============================================================

def create_eco_workflow():
    graph = StateGraph(EcoState)

    graph.add_node("scout_agent", scout_agent)
    graph.add_node("cleaner_agent_A", cleaner_agent_A)
    graph.add_node("cleaner_agent_B", cleaner_agent_B)
    graph.add_node("coordinator_agent", coordinator_agent)
    graph.add_node("winner_room_agent", winner_room_agent)

    graph.add_edge(START, "scout_agent")
    graph.add_edge("scout_agent", "cleaner_agent_A")
    graph.add_edge("cleaner_agent_A", "cleaner_agent_B")
    graph.add_edge("cleaner_agent_B", "coordinator_agent")

    graph.add_conditional_edges(
        "coordinator_agent",
        route_from_coordinator,
        {
            "retry_A": "cleaner_agent_A",
            "retry_B": "cleaner_agent_B",
            "retry_both": "cleaner_agent_A",  # flows -> B -> Coord  
            "stop": "winner_room_agent",
        },
    )

    graph.add_edge("winner_room_agent", END)

    return graph.compile()


# ============================================================
# Run
# ============================================================

def main():
    eco_wf = create_eco_workflow()

    # Save workflow diagram
    save_png(eco_wf, filename="eco_workflow.png")

    scenario = config["scenarios"]["pollution_cleanup"]
    console.print(f"\n🌍 Starting Scenario: {scenario['title']}\n", style="bold blue")

    state: EcoState = {"task": scenario["task"]}

    result = eco_wf.invoke(state)
    print_panel(f"Mission Result: {result}", config, "workflow_complete", use_markdown=True)


if __name__ == "__main__":
    main()
