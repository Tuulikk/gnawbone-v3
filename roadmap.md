# Gnawbone v3 — Roadmap

## Vision

Gnawbone är en **modulär AI-motor** byggd kring tre koncept:

- **Flowchains** — exekveringskedjor av noder (logik, AI, data, filer, HTTP)
- **Providers** — LLM-leverantörer (Ollama, OpenAI, LM Studio, Z.AI, fler via models.dev)
- **Webflows** — deklarativa UI-konfigurationer som omsluter flowchains

Allt är komponenter. Motorer av olika typer (agent, CLI, server, webflow) driver dessa på olika sätt.

## Varför v3?

| Problem | Lösning |
|---------|---------|
| v2 hade två parallella arkitekturer (function nodes + class nodes) | Enhetligt BaseNode-system |
| v2 försökte göra allt — chat app, QML, CLI, server | Modularisera: core, providers, webflows, agents |
| v2 saknade models.dev-integration | Automatisk provider/Model-discovery |
| v2 Webflows från legacy var tätt kopplat till Flask | Renodlat, ramverksoberoende |
| v2 hade stubbad/ostabil agentfunktionalitet | Agent som first-class citizen |

## Faser

### Fas 1: Foundation — Core Engine
**Mål:** Stabil flowchain-execution med modern nodarkitektur

- [x] FlowchainExecutor + DirectFlowExecutor
- [x] NodeRegistry (class-based, auto-discover)
- [x] VariableResolver
- [x] BaseNode med input/output-validering
- [x] Grundläggande nodtyper: echo, logic, data, flow control
- [x] JSON-format för flowchains

**Boss Battle:** Demo 1 — Hello Flowchain fungerar från CLI

### Fas 2: Provider System med models.dev
**Mål:** Unified LLM-interface med automatisk discovery

- [ ] BaseProvider, ProviderRegistry (från v2, utökat)
- [ ] OllamaProvider, OpenAIProvider (LM Studio, Z.AI, Azure, custom)
- [ ] models.dev-integration: hämta provider-lista, modeller, API-endpoints
- [ ] ModelDiscovery: kategorisering, filtrering, auto-select
- [ ] LM Studio nya REST API (v0.6+)

**Boss Battle:** `gnawbone discover` listar alla tillgängliga providers och modeller

### Fas 3: Agent System
**Mål:** Agenter som kan planera, använda verktyg och köra flowchains

- [ ] Agent class (multi-turn, tool calling, streaming)
- [ ] Tool/ToolRegistry (calculate, time, search, transform)
- [ ] FileTools (read, write, edit, list, search, find)
- [ ] NodeToolBridge (wrapar noder som agent-verktyg)
- [ ] Planner (skapa och exekvera planer)
- [ ] AgentFlowchainExecutor (agenter definierade som JSON-flowchains)

**Boss Battle:** Agent som kan "skapa en fil, läs in data, bearbeta med AI, spara resultat"

### Fas 4: Webflows — UI Layer
**Mål:** Deklarativa UI som kan rendering + interagera med flowchains

- [ ] Webflow JSON-schema (metadata, layout, komponenter, interaktioner)
- [ ] LayoutEngine (areas, templates, responsivitet)
- [ ] ComponentRenderer (chat, model selector, metrics, forms)
- [ ] Foundation nodes (pre-render data fetching)
- [ ] API endpoint generator (automatiska endpoints från webflow-config)
- [ ] Dynamic Webflow Store (skapa/redigera webflows i runtime)

**Boss Battle:** En chatt-webflow som renderas och fungerar med valfri provider

### Fas 5: API & Integration
**Mål:** Gnawbone som motor för andra projekt

- [ ] REST API (Flowchain execution, provider management, agent chat)
- [ ] MCP Server (Model Context Protocol)
- [ ] CLI (kommando-radsgränssnitt)
- [ ] WebSocket/SSE för streaming
- [ ] Python API (importera som bibliotek)

**Boss Battle:** `pip install gnawbone && python -m gnawbone.server` — fullt fungerande

### Fas 6: Produktion & Polish
**Mål:** Stabil, dokumenterad, testad

- [ ] Omfattande tester (unit, integration, e2e)
- [ ] Prestandaoptimering (Direct Flow, caching, lazy eval)
- [ ] Dokumentation (API, nodes, providers, webflows)
- [ ] Packetering (PyPI, Docker)
- [ ] Exempelprojekt och templates

## Nyckelfunktioner i v3

- **models.dev** — automatisk upptäckt av LLM-providers och modeller
- **LM Studio API v0.6+** — stöd för nya endpoints (models, embeddings, tools)
- **Webhooks** — flowchains kan triggas av externa händelser
- **Plugin-system** — enkelt att lägga till nya nodtyper, providers, komponenter
- **In-memory + persistent state** — sessionshantering för agenter
- **Säkerhet** — workspace-sandbox, path traversal prevention, rate limiting
