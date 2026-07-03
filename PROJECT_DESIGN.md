# 🌍 Eco-Rescue Multi-Agent System

An AI-powered multi-agent system built using **LangGraph**, **Google Gemini**, and **Python** to simulate autonomous environmental cleanup through collaboration between specialised AI agents.

The system combines heuristic path planning, LLM-based decision making, workflow orchestration, and animated visualisations to demonstrate intelligent coordination in a shared environment.

---

# Workflow Overview

![Workflow Diagram](outputs/eco_workflow.png)

---

# Multi-Agent Architecture

The Eco-Rescue system contains five specialised agents operating on a polluted grid environment. Two competing cleaner agents generate heuristic-based cleaning plans, an LLM Coordinator evaluates both approaches, and the winning strategy is reused in an additional environment.

Core behaviours demonstrated:

- Multi-agent reasoning
- Environment perception
- Heuristic path planning
- Agent coordination
- LLM-assisted evaluation
- Workflow orchestration
- Animated visualisation

---

# Environment

## EcoEnvironment

Implemented in `src/eco_env.py`.

The environment creates gridworlds containing clean (`🟩`) and polluted (`🟥`) cells and provides:

- Polluted coordinate extraction
- Emoji grid generation
- Console visualisation

Two environments are generated:

- Main 10×10 environment
- Winner 5×5 environment

---

# Agents

## 🛰️ Scout Agent

The Scout Agent is responsible for constructing and sensing the environment before any cleaning begins.

Responsibilities:

- Create the 10×10 environment
- Scan the grid using row-major traversal
- Detect polluted locations
- Generate an emoji representation
- Pass the environment state to both cleaner agents

---

## 🧹 Cleaner Agent A

**Heuristic:** Manhattan Distance

- Region: Left half (`x < 5`)
- Starting Position: `(0,0)`
- Strategy: Greedy nearest polluted tile

Example output:

![Cleaner A](cleaner_a.png)

---

## 🧹 Cleaner Agent B

**Heuristic:** Euclidean Distance

- Region: Right half (`x ≥ 5`)
- Starting Position: `(9,0)`
- Strategy: Greedy nearest polluted tile

Example output:

![Cleaner B](cleaner_b.png)

---

## 🤖 Coordinator Agent

The Coordinator Agent uses a Large Language Model (Google Gemini) to evaluate both cleaning plans.

Responsibilities:

- Compare Cleaner A and Cleaner B
- Select the most effective strategy
- Trigger retry logic when required
- Produce a human-readable explanation of the decision

Example output:

![Coordinator Output](image.png)

---

## 🏁 Winner Room Agent

The winning heuristic is reused in a separate 5×5 environment.

The Winner Room Agent:

- Creates a new environment
- Detects pollution
- Reuses the winning heuristic
- Generates the final cleanup animation

---

# Animations

## Combined Cleaner Simulation

![Combined Cleaner GIF](outputs/eco_cleaners_combined.gif)

The animation shows:

- Cleaner A and Cleaner B operating simultaneously
- Step-by-step cleaning
- Pollution removal
- Real-time heuristic behaviour

---

## Winner Room Simulation

![Winner Room GIF](outputs/eco_winner_room.gif)

Demonstrates how the winning strategy generalises to a new environment.

---

# Why Greedy Heuristics?

The cleaner agents always choose the closest polluted tile from their current position.

Cleaner A uses Manhattan distance while Cleaner B uses Euclidean distance, allowing the Coordinator Agent to compare two different planning strategies under identical environmental conditions.

---

# Retry Logic

The Coordinator Agent may produce one of four outcomes:

```
Retry-A
Retry-B
Retry-Both
Done
```

Only a single retry is permitted before a final decision is made.

---

# Technologies Used

| Category | Technologies |
|----------|--------------|
| Language | Python |
| AI Framework | LangGraph |
| LLM | Google Gemini |
| LLM Framework | LangChain |
| Configuration | YAML |
| Data Validation | Pydantic |
| Console UI | Rich |
| Animation | ImageIO |
| Workflow Visualisation | LangGraph |
| Version Control | Git & GitHub |

---

# Project Outputs

| Output | Description |
|---------|-------------|
| Workflow Diagram | Multi-agent execution flow |
| Combined Cleaner GIF | Simultaneous cleaning simulation |
| Winner Room GIF | Winning strategy applied to a second environment |

---

# Summary

This project demonstrates:

- Multi-Agent Systems (MAS)
- LangGraph workflow orchestration
- LLM-assisted decision making
- Greedy heuristic path planning
- Environment perception
- Agent coordination
- Animated simulation
- Python software engineering