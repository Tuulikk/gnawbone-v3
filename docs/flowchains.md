# Flowchains

En flowchain är en JSON-fil med en lista av steg (noder) som exekveras sekventiellt.

## Format

```json
{
  "name": "demo_hello",
  "description": "Basic echo flowchain",
  "flowchain": [
    {
      "node": "builtin.echo",
      "data": { "message": "Hello!" },
      "id": "step1"
    }
  ],
  "foundation": [
    {
      "node": "builtin.echo",
      "data": { "initialized": true },
      "id": "init"
    }
  ]
}
```

## Variable Resolution

| Syntax | Källa |
|--------|-------|
| `$prev.key` | Förra stegets output |
| `$step.id.key` | Specifikt stegs output |
| `$global.key` | Global data |
| `$foundation.key` | Foundation data |
| `$state.key` | State/context data |
| `$env.VAR` | Miljövariabel |
| `${key}` | Samma som ovan (alternativ syntax) |

## Inbyggda noder

| Nod | Kategori | Syfte |
|-----|----------|-------|
| `builtin.echo` | test | Returnerar input |
| `builtin.logic.if_else` | logic | Villkorsgren |
| `builtin.data.map` | data | Fältmappning |
| `builtin.flow.loop` | flow | Iteration |
