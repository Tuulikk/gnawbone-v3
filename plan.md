# Gnawbone v3 — Detaljerad Plan

## Översikt

Detta dokument innehåller samma faser som roadmap.md men med tekniska detaljer, filstruktur, imports, och implementationsordning.

---

## Fas 1: Foundation — Core Engine

### 1.1 Datastrukturer (`core/types.py`)

Inspirerat av gnawbone-v2 `core/types.py` men renare:

```python
@dataclass
class FlowchainStep:
    node: str              # "logic.if_else"
    data: dict             # {"condition": "$prev.value > 5"}
    id: str | None         # valfritt, för referenser
    inputs: dict | None    # {"input": "step_1.output"} — explicit data flow
    outputs: list[str] | None  # ["result", "metadata"]
    condition: str | None  # "$source.value == 'urgent'" — villkorad exekvering
    parallel: bool = False
    priority: int = 0

@dataclass
class FlowchainConfig:
    name: str
    description: str | None
    flowchain: list[FlowchainStep]
    foundation: list[FlowchainStep] | None
    global_data: dict | None

@dataclass
class ExecutionContext:
    prev_data: dict
    state_data: dict | None
    global_data: dict
    foundation_data: dict
    step_results: dict

@dataclass
class ExecutionResult:
    status: ExecutionStatus  # pending | running | completed | failed | cancelled
    data: dict
    error: str | None
    traceback: str | None
    execution_time: float | None
```

Skillnad från v2: `FlowchainStep.inputs` istället för `direct_inputs`, renare namn.

### 1.2 VariableResolver (`core/flowchain/resolver.py`)

Samma koncept som v2 men med utökad syntax:

- `$prev.field` — förra stegets output
- `$step.id.output` — specifikt stegs output
- `${global.key}` — global data
- `${foundation.key}` — foundation data
- `${state.key}` — state/context data
- `${env.VAR}` — miljövariabler
- `${input.key}` — ingångsdata
- `$source.field` — från direct_inputs

### 1.3 FlowchainExecutor (`core/flowchain/executor.py`)

Sekventiell exekvering med:
- Foundation nodes (körs först, pre-render data)
- Main flowchain (körs i ordning)
- Variable resolution på varje steps data innan exekvering
- Error handling per step (configurable: fail fast vs continue)
- Execution timing

### 1.4 DirectFlowExecutor (`core/flowchain/direct.py`)

Optimerad exekvering för stora flowchains:
- Topologisk sortering baserat på `inputs` dependencies
- Parallell exekvering av oberoende steg
- Caching av resultat
- Lazy evaluation (hoppa över steg vars condition är false)
- Prioritetskö

### 1.5 NodeSystem

#### BaseNode (`core/nodes/base.py`)
```python
class BaseNode(ABC):
    node_id: str
    node_type: str
    description: str
    inputs: list[NodeInput]
    outputs: list[NodeOutput]

    @abstractmethod
    def execute(self, data: dict) -> dict: ...
```

#### NodeRegistry (`core/nodes/registry.py`)
- Auto-discover från `nodes/`-katalog
- Stöd för både `BaseNode`-subclasses och funktionsbaserade noder
- Kategorisering: `node.category` (logic, data, ai, flow, file, http, meta, planning)

#### Inbyggda noder (`core/nodes/builtin/`)

| Nod | Kategori | Syfte |
|-----|----------|-------|
| `builtin.echo` | test | Returnerar input oförändrat |
| `builtin.logic.if_else` | logic | Villkorsgren |
| `builtin.logic.switch` | logic | Flervägsgren |
| `builtin.data.map` | data | Fältmappning |
| `builtin.data.merge` | data | Sammanslagning av data |
| `builtin.data.transform` | data | Transformation |
| `builtin.flow.loop` | flow | Iteration |
| `builtin.flow.parallel` | flow | Parallell exekvering |
| `builtin.flow.retry` | flow | Försök igen |
| `builtin.flow.subflow` | flow | Anropa sub-flowchain |

### 1.6 Flowchain JSON-format

```json
{
  "name": "demo_hello",
  "description": "Basic echo flowchain",
  "flowchain": [
    {
      "node": "builtin.echo",
      "data": {
        "message": "Hello, Gnawbone v3!"
      },
      "id": "step_1"
    }
  ]
}
```

Utökat format med inputs:
```json
{
  "node": "builtin.data.transform",
  "data": {
    "expression": "$prev.text | uppercase"
  },
  "id": "transform_1",
  "inputs": {
    "text": "echo_1.result"
  }
}
```

### 1.7 Tester

```bash
pytest tests/test_core.py -v
pytest tests/test_flowchains/ -v
```

---

## Fas 2: Provider System med models.dev

### 2.1 Arkitektur

```
providers/
├── base.py              # BaseProvider (abstract)
├── registry.py          # ProviderRegistry (singleton)
├── ollama.py            # OllamaProvider
├── openai.py            # OpenAIProvider + LM Studio, Z.AI, Azure, custom
├── message.py           # ChatMessage, ChatResponse, StreamChunk
└── discovery/
    ├── __init__.py
    ├── models_dev.py    # models.dev API-klient
    ├── local.py         # Lokal discovery (Ollama, LM Studio)
    └── selector.py      # ModelSelector
```

### 2.2 BaseProvider (`core/providers/base.py`)

```python
class BaseProvider(ABC):
    name: str
    capabilities: ProviderCapabilities  # streaming, tools, vision, etc.

    @abstractmethod
    def chat(self, messages: list[ChatMessage]) -> ChatResponse: ...
    @abstractmethod
    def chat_stream(self, messages: list[ChatMessage]) -> Generator[StreamChunk]: ...
    @abstractmethod
    def list_models(self) -> list[ModelInfo]: ...

    # Valfria
    def validate(self) -> bool: ...
    def embed(self, text: str) -> list[float]: ...
    def tools(self, messages, tools) -> ChatResponse: ...
```

### 2.3 models.dev-integration

**Ändpunkt:** `https://models.dev/api/providers`

**Funktionalitet:**
- Hämta lista över alla providers (OpenAI, Anthropic, Google, Groq, Together, etc.)
- Hämta modellista per provider med metadata (context length, pricing, capabilities)
- Auto-generera provider-konfigurationer
- Cacha resultat med TTL

**Användning:**
```python
from core.providers.discovery import ModelsDevDiscovery

discovery = ModelsDevDiscovery()
providers = discovery.fetch_providers()
# → [{"name": "openai", "models": ["gpt-4o", "gpt-4o-mini", ...]}, ...]

# Auto-registrera alla providers
registry = ProviderRegistry()
await discovery.register_all(registry)
```

### 2.4 LM Studio API v0.6+

Nya endpoints:
- `GET /v1/models` — lista modeller
- `POST /v1/chat/completions` — chat (OpenAI-kompatibelt)
- `POST /v1/embeddings` — embeddings
- `POST /v1/completions` — text completion

OpenAIProvider används för LM Studio (OpenAI-kompatibel), men med extra discovery:
```python
provider = create_lmstudio_provider(base_url="http://localhost:1234")
models = provider.list_models()
# → [ModelInfo(name="qwen2.5-coder-7b-instruct", ...), ...]
```

### 2.5 ModelDiscovery & ModelSelector

Från v2 men utökat med models.dev-data:
- Kategorisering: code, chat, reasoning, vision, embedding, general
- Storleksklass: tiny (<1B), small (1-3B), medium (3-13B), large (13-40B), xlarge (40B+)
- Auto-select baserat på uppgift
- Caching med TTL
- Filtrering (provider, kategori, storlek, capability)

---

## Fas 3: Agent System

### 3.1 Arkitektur

```
agents/
├── __init__.py
├── agent.py             # Agent class
├── tools.py             # Tool, ToolRegistry
├── tools/
│   ├── builtin.py       # calculate, time, transform
│   ├── files.py         # file read/write/edit/list/search
│   └── nodes.py         # NodeToolBridge
├── planner.py           # Plan, PlanStep, PlanExecutor
├── flowchain.py         # AgentFlowchainExecutor
└── session.py           # Conversation history, sessions
```

### 3.2 Agent (`core/agents/agent.py`)

```python
class Agent:
    def __init__(self, name: str, provider: str, model: str, tools: ToolRegistry):
        ...

    def chat(self, message: str) -> str: ...
    def chat_stream(self, message: str) -> Generator[str]: ...
    def add_tool(self, tool: Tool): ...
    def reset(self): ...
```

Tool calling via:
- OpenAI tool format (function calling)
- Ollama tool format
- ```tool``` code blocks i text (fallback)

### 3.3 Tools

| Tool | Kategori | Syfte |
|------|----------|-------|
| `calculate` | builtin | Matematiska uttryck |
| `get_time` | builtin | Tid/datum |
| `search_text` | builtin | Textmönstersökning |
| `transform_text` | builtin | Textomvandling |
| `file_read` | file | Läs fil |
| `file_write` | file | Skriv fil |
| `file_edit` | file | Redigera fil |
| `file_list` | file | Lista katalog |
| `file_search` | file | Sök i filer |
| `file_find` | file | Hitta filer |
| `run_node` | node | Kör valfri nod |
| `run_flowchain` | node | Kör flowchain |

### 3.4 Planner (`core/agents/planner.py`)

Agent kan skapa och exekvera flerstegsplaner:
```python
plan = agent.plan("Läs README.md, hitta alla TODO, skapa en rapport")
# → Plan(steps=[
#     PlanStep(id="1", tool="file_read", args={"path": "README.md"}),
#     PlanStep(id="2", tool="search_text", args={"pattern": "TODO"}),
#     PlanStep(id="3", tool="file_write", args={"path": "TODO.md"}),
# ])
result = agent.execute(plan)
```

### 3.5 AgentFlowchainExecutor

Agenter definierade som JSON-flowchains (från v2, stabiliserat):
```json
{
  "name": "code_reviewer",
  "type": "agent",
  "provider": "ollama",
  "model": "qwen2.5-coder:7b",
  "tools": ["file_read", "file_search", "run_node"],
  "flowchain": [
    {"id": "read", "node": "file.read", "data": {"path": "${input.path}"}},
    {"id": "review", "node": "ai.prompt", "data": {"prompt": "Review this code: $read.content"}},
    {"id": "save", "node": "file.write", "data": {"path": "${input.path}.review.md", "content": "$review.response"}}
  ]
}
```

---

## Fas 4: Webflows — UI Layer

### 4.1 Arkitektur

```
webflows/
├── manager.py           # WebflowManager — load, validate, render
├── schema.py            # JSON-schema för webflows
├── layout.py            # LayoutEngine — areas, templates, CSS
├── components/
│   ├── base.py          # BaseComponent
│   ├── chat.py          # Chat-komponent
│   ├── model_selector   # Provider/model-väljare
│   ├── metrics.py       # System metrics
│   └── forms.py         # Formulärkomponenter
├── styles/              # CSS per webflow-type
└── schemas/             # JSON-scheman för validering
```

### 4.2 Webflow JSON-format (moderniserat)

```json
{
  "meta": {
    "title": "AI Chat",
    "type": "chat",
    "version": "3.0.0"
  },
  "layout": {
    "template": "two_column",
    "areas": {
      "sidebar": {
        "components": [{"type": "model_selector", "id": "model_sel"}]
      },
      "main": {
        "components": [
          {"type": "chat_display", "id": "chat"},
          {"type": "chat_input", "id": "input"}
        ]
      }
    }
  },
  "backend": {
    "foundation_nodes": [
      {"node": "provider.list_models", "data": {}, "output_key": "models"}
    ],
    "api": {
      "send_message": {
        "flowchain": [
          {"node": "ai.chat", "data": {"message": "${input.text}", "provider": "${state.provider}"}},
          {"node": "builtin.echo", "data": {"response": "$prev.response"}}
        ]
      }
    }
  }
}
```

Skillnad från legacy:
- Renare meta (istället för `webflow_metadata`)
- `<template>` istället för `<base_template>`
- `backend.api` istället för `backend_integration.api_endpoints`
- Inga stabilitets-/compatibility-fält i onödan

### 4.3 Layout Engine

- Template-baserad (två kolumner, en kolumn, sidebar + main, header + content + footer)
- CSS custom properties för theming
- Responsiv design (mobile-first)
- Komponenter kan nästlas

### 4.4 Renderer

```python
class WebflowRenderer:
    def render(self, config: dict, context: dict) -> str:
        """
        1. Kör foundation nodes
        2. Välj template baserat på config.layout.template
        3. Rendera varje area
        4. Rendera varje komponent i arean
        5. Applicera CSS
        6. Returnera HTML
        """
```

Renderern är ramverksoberoende — returnerar HTML+CSS som kan serveras av Flask, FastAPI, eller annat.

---

## Fas 5: API & Integration

### 5.1 REST API

| Endpoint | Metod | Syfte |
|----------|-------|-------|
| `/api/v1/flowchain/execute` | POST | Kör flowchain |
| `/api/v1/chat/completions` | POST | Chat (OpenAI-kompatibelt) |
| `/api/v1/providers` | GET | Lista providers |
| `/api/v1/providers/{name}/models` | GET | Lista modeller |
| `/api/v1/agents/{name}/chat` | POST | Agent chat |
| `/api/v1/webflows` | GET | Lista webflows |
| `/api/v1/webflows/{name}/render` | GET | Rendera webflow |
| `/api/v1/health` | GET | Status |

### 5.2 MCP Server

Model Context Protocol-server som exponerar:
- Flowchain execution som tools
- Provider management som resources
- Agent chat som prompts

### 5.3 CLI

```bash
gnawbone run flowchain.json              # Kör flowchain
gnawbone chat --provider ollama          # Interaktiv chat
gnawbone discover                        # Upptäck providers
gnawbone agent --name "code" "Skriv test"  # Agent
gnawbone webflow render chat_webflow.json  # Rendera webflow
gnawbone serve                           # Starta server
```

### 5.4 Python API

```python
from gnawbone import Gnawbone

gb = Gnawbone()

# Kör flowchain
result = gb.run("demo_hello.json")

# Chat med provider
response = gb.chat("ollama", "llama3.2", "Hello!")

# Agent
agent = gb.create_agent(name="helper", provider="ollama")
response = agent.chat("Skapa en README fil")
```

---

## Fas 6: Produktion & Polish

### 6.1 Tester
- Unit tests för varje modul
- Integration tests (provider connectivity)
- E2e tests (fullständiga flowchains)
- Prestandatester (jämförelse med v2)

### 6.2 Dokumentation
- API-referens (OpenAPI/Swagger)
- Nodes referens
- Providers guide
- Webflows guide
- Exempel

### 6.3 Packetering
- PyPI-paket
- Docker image
- GitHub Actions CI/CD

---

## Teknikbeslut

| Beslut | Val | Anledning |
|--------|-----|-----------|
| Språk | Python 3.11+ | Modern typing, perf, kompatibilitet |
| Byggsystem | PDM eller uv | Modernare än setuptools |
| Validering | Pydantic v2 | Bättre än dataclasses för runtime validering |
| HTTP | httpx | Async-stöd, modernare än requests |
| Serialisering | orjson | Snabbare json |
| CLI | click eller typer | Beprövat |
| Server | FastAPI (valfritt) | För web API, men core är ramverksoberoende |
| Templating | Jinja2 | För webflow-rendering |

## Vad tas från v2

- `core/types.py` — datastrukturer (förbättrade)
- `core/flowchain_executor.py` — exekveringslogik (renare)
- `core/node_registry.py` — nod-discovery (utökat)
- `core/providers/` — provider-system (utökat med models.dev)
- `core/agent/` — agent-system (stabiliserat)
- `core/variable_resolver.py` — variable resolution (utökad syntax)

## Vad tas från legacy

- `webflow_manager.py` — webflow-koncept (förenklat)
- `webflow_api_router.py` — dynamisk API-generering (moderniserat)
- LayoutEngine + ComponentRenderer (ramverksoberoende)

## Vad är nytt i v3

- models.dev integration
- LM Studio API v0.6+ stöd
- Enhetligt BaseNode-system (inga fler parallella arkitekturer)
- Ramverksoberoende webflow-renderer
- Förbättrad variable resolution
- Plugin-arkitektur
- Modernare Python (3.11+, Pydantic v2, orjson, httpx)
