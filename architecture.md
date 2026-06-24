# Gnawbone v3 — Arkitektur

## Översikt

```
┌─────────────────────────────────────────────────────────────┐
│                        Gnawbone v3                          │
│                                                             │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐   │
│  │  Core    │  │Providers │  │  Agents  │  │ Webflows │   │
│  │  Engine  │  │          │  │          │  │          │   │
│  └────┬─────┘  └────┬─────┘  └────┬─────┘  └────┬─────┘   │
│       │              │             │              │          │
│       └──────────────┴─────────────┴──────────────┘          │
│                              │                                │
│                         ┌────┴─────┐                         │
│                         │   API    │                         │
│                         │ REST/MCP │                         │
│                         └──────────┘                         │
└─────────────────────────────────────────────────────────────┘
```

## Moduler

### Core Engine

Hjärtat i Gnawbone. Hanterar flowchain-exekvering och noder.

```
core/
├── flowchain/
│   ├── executor.py     # Sekventiell exekvering
│   ├── direct.py       # Direct Flow (optimerad/parallell)
│   └── resolver.py     # Variable resolution
├── nodes/
│   ├── base.py         # BaseNode (ABC)
│   ├── registry.py     # NodeRegistry (auto-discover)
│   └── builtin/        # Inbyggda noder
└── types.py            # Datastrukturer
```

**Data flow:**
```
FlowchainConfig → FlowchainExecutor → NodeRegistry → BaseNode.execute() → ExecutionResult
                        │
                        ↓
                 VariableResolver
                 ($prev, $step, ${global})
```

**Två exekveringslägen:**
1. **Sequential** — steg för steg i given ordning, enkelt och förutsägbart
2. **Direct Flow** — topologiskt sorterad, parallell där möjligt, lazy evaluation

### Provider System

Unified interface för alla LLM-leverantörer.

```
providers/
├── base.py          # BaseProvider (ABC)
├── registry.py      # ProviderRegistry (singleton)
├── message.py       # ChatMessage, ChatResponse, StreamChunk
├── ollama.py        # OllamaProvider
├── openai.py        # OpenAIProvider
└── discovery/
    ├── models_dev.py  # models.dev API
    ├── local.py       # Lokal discovery
    └── selector.py    # ModelSelector
```

**Provider-typer:**

| Provider | Klass | API-bas |
|----------|-------|---------|
| Ollama | `OllamaProvider` | `localhost:11434` |
| LM Studio | `OpenAIProvider` | `localhost:1234` |
| OpenAI | `OpenAIProvider` | `api.openai.com` |
| Z.AI | `OpenAIProvider` | `api.z.ai` |
| Azure | `OpenAIProvider` | `<custom>` |
| Custom | `OpenAIProvider` | `<custom>` |
| models.dev discovery | `ModelsDevDiscovery` | `models.dev/api` |

### Agent System

Agenter kombinerar providers, tools och flowchains.

```
agents/
├── agent.py         # Agent (multi-turn, tools, streaming)
├── tools.py         # Tool, ToolRegistry
├── tools/
│   ├── builtin.py   # calculate, time, transform
│   ├── files.py     # File operations
│   └── nodes.py     # NodeToolBridge
├── planner.py       # Plan, PlanStep, PlanExecutor
├── flowchain.py     # AgentFlowchainExecutor
└── session.py       # Sessionshantering
```

**Agent data flow:**
```
User → Agent.chat()
         │
         ├──→ Provider.chat() (utan tools → svar direkt)
         │
         └──→ Provider.chat() (med tools)
                  │
                  ↓
              Tool calling loop:
              1. LLM svarar med tool call
              2. Agent anropar tool
              3. Resultat skickas tillbaka till LLM
              4. LLM genererar slutligt svar
                  │
                  ↓
              Svar till användaren
```

### Webflows (UI Layer)

Deklarativ UI som renderas från JSON.

```
webflows/
├── manager.py       # WebflowManager
├── schema.py        # JSON-schema
├── layout.py        # LayoutEngine
├── components/      # UI-komponenter
│   ├── base.py
│   ├── chat.py
│   ├── model_selector.py
│   ├── metrics.py
│   └── forms.py
└── styles/          # CSS
```

**Webflow data flow:**
```
Webflow JSON → WebflowManager.load()
                  │
                  ↓
              WebflowManager.render()
                  │
                  ├──→ Kör foundation_nodes (pre-render data)
                  │
                  ↓
              LayoutEngine.render_layout()
                  │
                  ├──→ Välj template
                  ├──→ Rendera areas
                  ├──→ Rendera komponenter
                  └──→ Applicera CSS
                  │
                  ↓
              HTML + CSS
```

### API Layer

Flera sätt att interagera med Gnawbone.

```
api/
├── rest.py       # FastAPI/Flask blueprint
├── mcp.py        # MCP Server
├── cli.py        # CLI (click/typer)
└── python.py     # Python API (importera som bibliotek)
```

---

## Beroenden

```
gnawbone
├── core           # Inga externa beroenden (standard library only)
├── providers      # httpx (för API-anrop)
├── agents         # core + providers
├── webflows       # Jinja2 (för templating)
└── api
    ├── rest       # FastAPI (valfritt)
    ├── mcp        # mcp (valfritt)
    ├── cli        # click/typer (valfritt)
    └── python     # Inga extra beroenden
```

---

## Designprinciper

1. **Ramverksoberoende** — core, providers, agents, webflows beror inte på FastAPI/Flask
2. **Modulär** — varje modul kan användas separat
3. **Typat** — full typing med Python 3.11+
4. **Testbart** — alla komponenter mockbara
5. **Utbyggbart** — plugins för nya noder, providers, komponenter
6. **Säkert** — workspace-sandbox, input-validering, rate limiting
