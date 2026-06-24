# Gnawbone v3 — Att göra

## Fas 1: Core Engine — KLAR ✅

- [x] `core/types.py` — datastrukturer
- [x] `core/nodes/base.py` — BaseNode
- [x] `core/nodes/registry.py` — NodeRegistry
- [x] `core/nodes/builtin/echo.py` — echo-nod
- [x] `core/nodes/builtin/logic/if_else.py` — villkorsnod
- [x] `core/nodes/builtin/data/map.py` — fältmappning
- [x] `core/nodes/builtin/flow/loop.py` — loop-nod
- [x] `core/flowchain/resolver.py` — VariableResolver
- [x] `core/flowchain/executor.py` — FlowchainExecutor
- [ ] `core/flowchain/direct.py` — DirectFlowExecutor
- [x] `pyproject.toml` — projektkonfiguration
- [x] Demo 1: Hello Flowchain
- [x] 12 tester ✅

## Fas 2: Provider System (pågående)

- [ ] `core/providers/__init__.py`
- [ ] `core/providers/base.py` — BaseProvider, ProviderCapabilities
- [ ] `core/providers/message.py` — ChatMessage, ChatResponse, StreamChunk, ModelInfo
- [ ] `core/providers/registry.py` — ProviderRegistry
- [ ] `core/providers/ollama.py` — OllamaProvider
- [ ] `core/providers/openai.py` — OpenAIProvider (LM Studio, Z.AI, Azure, custom)
- [ ] `core/providers/discovery/__init__.py`
- [ ] `core/providers/discovery/models_dev.py` — models.dev-klient
- [ ] `core/providers/discovery/selector.py` — ModelSelector
- [ ] Tester
- [ ] Demo 2: `gnawbone discover` listar providers

## Fas 3: Agent System

- [ ] `core/agents/agent.py` — Agent
- [ ] `core/agents/tools.py` — Tool, ToolRegistry
- [ ] `core/agents/tools/builtin.py` — calculate, time, transform
- [ ] `core/agents/tools/files.py` — file operations
- [ ] `core/agents/tools/nodes.py` — NodeToolBridge
- [ ] `core/agents/planner.py` — Plan, PlanExecutor
- [ ] `core/agents/flowchain.py` — AgentFlowchainExecutor
- [ ] `core/agents/session.py` — sessionshantering
- [ ] Tester
- [ ] Demo 3: Agent som läser/redigerar/skriver fil

## Fas 4: Webflows

- [ ] `webflows/schema.py` — JSON-schema
- [ ] `webflows/manager.py` — WebflowManager
- [ ] `webflows/layout.py` — LayoutEngine
- [ ] `webflows/components/base.py` — BaseComponent
- [ ] `webflows/components/chat.py` — Chat-komponent
- [ ] `webflows/components/model_selector.py` — Model selector
- [ ] Tester
- [ ] Demo 4: Chat-webflow som renderas och fungerar

## Fas 5: API

- [ ] `api/python.py` — Python API
- [ ] `api/cli.py` — CLI
- [ ] `api/rest.py` — REST API
- [ ] `api/mcp.py` — MCP Server
- [ ] Tester
- [ ] Demo 5: `pip install gnawbone && python -m gnawbone.server`

## Fas 6: Produktion

- [ ] Omfattande tester
- [ ] Dokumentation
- [ ] Docker
- [ ] CI/CD
- [ ] PyPI-publicering
