# 🌍 Eco-Rescue Multi-Agent System

An AI-powered multi-agent system built using **Python**, **LangGraph**, and **Google Gemini** that simulates autonomous environmental cleanup through collaboration between specialised AI agents.

The project demonstrates multi-agent reasoning, heuristic path planning, workflow orchestration, and LLM-assisted decision-making in a shared grid environment.

---

## 🚀 Features

- 🛰️ Scout Agent for environment perception
- 🧹 Two autonomous Cleaner Agents using different path-planning heuristics
- 📐 Manhattan vs Euclidean greedy heuristic comparison
- 🤖 LLM-powered Coordinator Agent using Google Gemini
- 🔁 Retry workflow for alternative planning strategies
- 🏁 Winner Room Agent that reuses the best-performing heuristic
- 🎥 Animated simulations showing agent behaviour
- 📊 Workflow visualisation using LangGraph

---

## 🖼️ Project Demonstration

### Workflow

![Workflow Diagram](outputs/eco_workflow.png)

### Multi-Agent Cleanup

![Combined Cleaner Simulation](outputs/eco_cleaners_combined.gif)

### Winner Room Simulation

![Winner Room Simulation](outputs/eco_winner_room.gif)

---

## 🏗️ Multi-Agent Architecture

```
Scout Agent
      │
      ▼
Cleaner Agent A (Manhattan)
      │
      ▼
Cleaner Agent B (Euclidean)
      │
      ▼
LLM Coordinator Agent
      │
      ▼
Winner Room Agent
```

Each agent has a specialised responsibility, allowing the system to simulate collaborative decision-making within a shared environment.

---

## 🛠️ Technologies Used

- Python
- LangGraph
- LangChain
- Google Gemini API
- Pydantic
- Rich
- YAML
- ImageIO
- Git & GitHub

---

## 📂 Project Structure

```text
eco-rescue-multi-agent-system/
│
├── src/
├── config/
├── outputs/
├── PROJECT_DESIGN.md
├── requirements.txt
└── README.md
```

---

## ⚙️ Installation

Clone the repository:

```bash
git clone https://github.com/amrrelbassiouni-ai/eco-rescue-multi-agent-system.git
cd eco-rescue-multi-agent-system
```

Install the required packages:

```bash
pip install -r requirements.txt
```

### Google Gemini API Configuration

This project uses the **Google Gemini API**.

1. Generate a free API key from Google AI Studio:
   https://aistudio.google.com/app/apikey

2. Open:

```text
config/eco_config.yaml
```

3. Replace:

```yaml
api_key: "YOUR_GOOGLE_API_KEY_HERE"
```

with your own Google Gemini API key.

### Run the Project

```bash
python3 src/eco_agents.py
```

---

## 📖 Documentation

A detailed explanation of the system architecture, agent behaviours, heuristic planning strategies, workflow design, and implementation decisions is available in:

**PROJECT_DESIGN.md**

---

## 🎯 Learning Outcomes

This project demonstrates practical experience with:

- Multi-Agent Systems (MAS)
- Large Language Model (LLM) integration
- Workflow orchestration with LangGraph
- Greedy heuristic path planning
- Environment perception and coordination
- Autonomous agent collaboration
- AI software engineering using Python