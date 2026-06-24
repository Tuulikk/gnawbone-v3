# Gnawbone v3 — Arkitekturöversikt

```
                  ┌───────────┐
                  │   CLI     │
                  │ gnawbone  │
                  └─────┬─────┘
                        │
        ┌───────────────┼───────────────┐
        │               │               │
   ┌────┴────┐   ┌──────┴──────┐   ┌────┴────┐
   │  REST   │   │    MCP     │   │ Python  │
   │   API   │   │   Server   │   │   API   │
   └────┬────┘   └──────┬──────┘   └────┬────┘
        │               │               │
        └───────────────┼───────────────┘
                        │
              ┌─────────┴─────────┐
              │     Gnawbone      │
              │    (orchestrator)  │
              └─────────┬─────────┘
                        │
        ┌───────────────┼───────────────┐
        │               │               │
   ┌────┴────┐   ┌──────┴──────┐   ┌────┴────┐
   │  Core   │   │  Providers  │   │ Agents  │
   │ Engine  │   │             │   │         │
   └─────────┘   └─────────────┘   └─────────┘
```

**Flowchain-exekvering:**
```
JSON → FlowchainConfig → FlowchainExecutor → NodeRegistry → BaseNode → Result
                                │
                          VariableResolver
                          ($prev, $step, $global)
```
