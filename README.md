# HITL Demo

A minimal CrewAI Flow that parses numbers from natural language, adds them using an agent with a tool, then asks a human to approve the result via a Human-in-the-Loop (HITL) step. If rejected, the agent retries (up to 3 attempts).

When deployed to CrewAI Enterprise, the HITL step uses the platform's native email approval system. Locally, it falls back to console input.

## Installation

Requires Python >=3.11 <3.14 and [UV](https://docs.astral.sh/uv/).

```bash
pip install uv
crewai install
```

Add your `OPENAI_API_KEY` to the `.env` file.

## Running

```bash
# Default input: "eighty two and 53"
crewai run

# Custom input
ADD_INPUT="31 & 44" crewai run
ADD_INPUT="22+1" crewai run
ADD_INPUT="one hundred and seven plus twelve" crewai run
```

## How It Works

1. **capture_inputs** - Reads `ADD_INPUT` from environment (defaults to "eighty two and 53")
2. **run_agent** - A standalone agent parses the natural language and uses `AddNumbersTool` to compute the sum
3. **review_result** - Presents the result for human approval (`@human_feedback`)
4. **handle_approved** - Flow completes
5. **handle_rejected** - Agent retries with the reviewer's feedback (up to 3 attempts)

## Project Structure

```
src/hitl_demo/
├── main.py              # AddNumbersFlow definition
└── tools/
    └── custom_tool.py   # AddNumbersTool
```
