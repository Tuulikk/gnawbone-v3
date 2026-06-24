# Gnawbone v3

Modulär AI-motor — flowchains, providers, agenter, webflows.

## Installation

```bash
cd gnawbone-v3
pip install -e .
```

## Kom igång

```bash
# Lista noder
gnawbone list

# Kör demo
gnawbone run demo_flowchains/demo_1_hello.json

# Upptäck lokala LLM-providers
gnawbone discover

# Starta REST API
gnawbone serve
```

## Dokumentation

Se [docs/](docs/) för detaljerad dokumentation:
- [Flowchains](docs/flowchains.md)
- [Providers](docs/providers.md)
- [Agents](docs/agents.md)
- [Webflows](docs/webflows.md)
- [API](docs/index.md)
- [Arkitektur](docs/architecture.md)

## Tester

```bash
python3 tests/test_core.py       # 12 tester
python3 tests/test_providers.py  # 24 tester
python3 tests/test_agents.py     # 22 tester
python3 tests/test_webflows.py   # 16 tester
python3 tests/test_api.py        # 13 tester
```

Totalt: 87 tester

## Licens

MPL 2.0
