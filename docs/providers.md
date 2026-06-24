# Providers

Providers är LLM-leverantörer som agenten använder för chat och tool calling.

## Inbyggda providers

| Provider | Klass | API |
|----------|-------|-----|
| Ollama | `OllamaProvider` | `localhost:11434` |
| LM Studio | `OpenAIProvider` | `localhost:1234/v1` |
| OpenAI | `OpenAIProvider` | `api.openai.com/v1` |
| Azure | `OpenAIProvider` | `<res>.openai.azure.com` |
| Custom | `OpenAIProvider` | valfri URL |

## Användning

```python
from gnawbone.core.providers import register_default_providers
from gnawbone.core.providers.openai import create_lmstudio_provider

registry = ProviderRegistry.get_instance()
registry.register("ollama", OllamaProvider())
registry.register("lmstudio", create_lmstudio_provider())
```

## models.dev

Automatisk upptäckt av providers och modeller:

```python
from gnawbone.core.providers.discovery import ModelsDevDiscovery

discovery = ModelsDevDiscovery()
providers = await discovery.fetch_providers()
models = await discovery.fetch_models("openai")
```
