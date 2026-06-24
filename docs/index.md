# Gnawbone v3

Modulär AI-motor med flowchains, providers, agenter och webflows.

```bash
pip install -e .
gnawbone --help
```

## CLI

| Kommando | Syfte |
|----------|-------|
| `gnawbone run <file>` | Kör en flowchain från JSON |
| `gnawbone discover` | Upptäck lokala providers/modeller |
| `gnawbone chat` | Interaktiv chat |
| `gnawbone list` | Lista registrerade noder |
| `gnawbone webflow <file>` | Rendera en webflow till HTML |
| `gnawbone serve` | Starta REST API-server |

## Python API

```python
from gnawbone import Gnawbone

gb = Gnawbone()

# Kör flowchain
result = gb.run_flowchain("demo_flowchains/demo_1_hello.json")

# Chat
response = gb.chat("ollama", "Hej!", model="llama3.2")

# Agent
agent = gb.create_agent(provider="ollama")
response = await agent.chat("Skapa en README")
```

## REST API

```bash
gnawbone serve           # localhost:8080
curl localhost:8080/api/v1/health
curl localhost:8080/api/v1/providers
curl -X POST localhost:8080/api/v1/chat/completions \
  -d '{"provider":"ollama","messages":[{"role":"user","content":"Hej"}]}'
```

## MCP Server

```bash
python3 -m gnawbone.api.mcp
```
