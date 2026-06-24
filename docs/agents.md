# Agents

Agenter kombinerar LLM-providers med tools för att utföra uppgifter.

## Skapa en agent

```python
from gnawbone import Gnawbone

gb = Gnawbone()
agent = gb.create_agent(
    name="assistent",
    provider="ollama",
    model="llama3.2",
    system_prompt="Du är en hjälpsam assistent.",
    tools_enabled=True,
    workspace="/home/user/projekt",
)
```

## Tools

| Tool | Kategori | Syfte |
|------|----------|-------|
| `calculate` | builtin | Matematik |
| `get_current_time` | builtin | Tid/datum |
| `search_text` | builtin | Regex-sökning |
| `transform_text` | builtin | Textomvandling |
| `file_read` | file | Läs fil |
| `file_write` | file | Skriv fil |
| `file_edit` | file | Find & replace |
| `file_list` | file | Lista katalog |
| `file_search` | file | Sök i filer |
| `run_node` | node | Kör valfri nod |

## Planer

```python
from gnawbone.core.agents import Plan, PlanStep, PlanExecutor

plan = Plan(goal="Summera README", steps=[
    PlanStep(id="1", description="Läs fil", tool="file_read", args={"path": "README.md"}),
    PlanStep(id="2", description="Summera", tool="transform_text",
             args={"text": "$result", "operation": "count"}),
])
executor = PlanExecutor(agent.tools)
result = executor.execute(plan)
```
