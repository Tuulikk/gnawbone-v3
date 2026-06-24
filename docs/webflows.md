# Webflows

Webflows är deklarativa UI-konfigurationer i JSON som renderas till HTML.

## Format

```json
{
  "meta": { "title": "Chat", "type": "chat" },
  "layout": {
    "template": "two_column",
    "areas": {
      "sidebar": {
        "components": [
          { "type": "model_selector", "id": "ms1" }
        ]
      },
      "main": {
        "components": [
          { "type": "chat_display", "id": "chat1" },
          { "type": "chat_input", "id": "input1" }
        ]
      }
    }
  }
}
```

## Templates

| Template | Layout |
|----------|--------|
| `one_column` | En kolumn |
| `two_column` | Sidebar + main |
| `three_column` | Sidebar vänster + main + sidebar höger |

## Komponenter

| Komponent | Syfte |
|-----------|-------|
| `chat_display` | Chattmeddelanden |
| `chat_input` | Textfält + skicka-knapp |
| `model_selector` | Välj modell |
| `markdown` | Markdown-innehåll |
| `metrics` | Metrik-kort |
| `button` | Knapp |
| `text` | Text |

## CLI

```bash
gnawbone webflow examples/chat.json --output chat.html
```
