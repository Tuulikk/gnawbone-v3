from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from gnawbone.core.flowchain.executor import FlowchainExecutor
from gnawbone.core.nodes.registry import NodeRegistry
from gnawbone.core.providers.message import ModelCategory
from gnawbone.core.providers.registry import ProviderRegistry
from gnawbone.core.providers.ollama import OllamaProvider
from gnawbone.core.providers.openai import (
    create_lmstudio_provider,
    create_openai_provider,
    create_custom_openai_provider,
)
from gnawbone.core.providers.discovery.models_dev import (
    ModelsDevDiscovery,
)
from gnawbone.core.providers.discovery.selector import (
    ModelFilter,
    ModelSelector,
)
from gnawbone.core.types import FlowchainConfig, FlowchainStep


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="gnawbone",
        description="Gnawbone v3 — modular AI engine",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    # run
    run_parser = sub.add_parser(
        "run", help="Run a flowchain from a JSON file"
    )
    run_parser.add_argument("file", help="Path to flowchain JSON file")
    run_parser.add_argument(
        "--data", "-d", help="JSON string with input data"
    )

    # discover
    disc = sub.add_parser(
        "discover",
        help="Discover available providers and models",
    )
    disc.add_argument(
        "--provider", "-p", help="Filter by provider name"
    )
    disc.add_argument(
        "--category", "-c", help="Filter by category (code, chat, reasoning, vision)"
    )
    disc.add_argument(
        "--query", "-q", help="Search query for model names"
    )
    disc.add_argument(
        "--online", action="store_true", help="Fetch from models.dev"
    )

    # chat
    chat_parser = sub.add_parser(
        "chat", help="Interactive chat with a provider"
    )
    chat_parser.add_argument(
        "--provider",
        "-p",
        default="ollama",
        help="Provider name (ollama, lmstudio, openai)",
    )
    chat_parser.add_argument(
        "--model", "-m", help="Model name"
    )

    # list
    list_parser = sub.add_parser(
        "list", help="List registered nodes"
    )
    list_parser.add_argument(
        "--category", "-c", help="Filter by category"
    )

    # webflow
    wf = sub.add_parser(
        "webflow", help="Render a webflow to HTML"
    )
    wf.add_argument("file", help="Path to webflow JSON file")
    wf.add_argument(
        "--output", "-o", help="Output HTML file (default: print to stdout)"
    )

    # serve
    serve_parser = sub.add_parser(
        "serve", help="Start REST API server"
    )
    serve_parser.add_argument(
        "--host", default="0.0.0.0", help="Host to bind to"
    )
    serve_parser.add_argument(
        "--port", "-p", type=int, default=8080, help="Port to listen on"
    )

    return parser


def cmd_run(args: argparse.Namespace) -> int:
    path = Path(args.file)
    if not path.exists():
        print(f"File not found: {path}", file=sys.stderr)
        return 1

    with open(path) as f:
        raw = json.load(f)

    config = FlowchainConfig(
        name=raw.get("name", ""),
        description=raw.get("description"),
        flowchain=[FlowchainStep(**s) for s in raw.get("flowchain", [])],
        foundation=[
            FlowchainStep(**s)
            for s in raw.get("foundation", [])
        ]
        or None,
    )

    state_data = None
    if args.data:
        try:
            state_data = json.loads(args.data)
        except json.JSONDecodeError as e:
            print(f"Invalid JSON data: {e}", file=sys.stderr)
            return 1

    registry = NodeRegistry()
    executor = FlowchainExecutor(node_registry=registry)
    result = executor.execute(config, state_data=state_data)

    if result.success:
        print(json.dumps(result.data, ensure_ascii=False, indent=2))
        return 0
    else:
        print(f"Error: {result.error}", file=sys.stderr)
        return 1


def _print_models(models: list, indent: str = "") -> None:
    if not models:
        print(f"{indent}  (inga modeller hittades)")
        return
    for m in models:
        tags = ", ".join(m.get("capabilities", [])) if isinstance(m.get("capabilities"), list) else ""
        ctx = m.get("context_length", 0)
        ctx_str = f" ({ctx} ctx)" if ctx else ""
        print(f"{indent}  - {m['provider']}/{m.get('model', m.get('id'))}{ctx_str}")
        if tags:
            print(f"{indent}    [{tags}]")


async def cmd_discover(args: argparse.Namespace) -> int:
    registry = ProviderRegistry.get_instance()

    if args.online:
        print("🔍 Fetching from models.dev...")
        discovery = ModelsDevDiscovery()
        providers = await discovery.fetch_providers()
        print(f"\nFound {len(providers)} providers:")
        for p in providers:
            name = p.get("name", p.get("id", "?"))
            desc = p.get("description", "")
            print(f"  - {name}")
            if desc:
                print(f"    {desc[:120]}")

            models = await discovery.fetch_models(name)
            if models:
                print(f"    models: {len(models)}")
            else:
                print(f"    (no model data)")
        return 0

    # Local discovery
    print("🔍 Discovering local providers...")

    # Ollama
    try:
        ollama = OllamaProvider()
        await ollama.validate()
        registry.register("ollama", ollama)
        models = await ollama.list_models()
        print(f"\n  ✅ ollama (localhost:11434)")
        if args.query or args.category:
            sel = ModelSelector()
            mfilter = ModelFilter(
                query=args.query or "",
                categories=[ModelCategory(args.category)] if args.category else None,
            )
            models = sel.filter_models(models, mfilter)
        _print_models(models, "  ")
    except Exception as e:
        print(f"\n  ❌ ollama: {e}")

    # LM Studio
    try:
        lmstudio = create_lmstudio_provider()
        await lmstudio.validate()
        registry.register("lmstudio", lmstudio)
        models = await lmstudio.list_models()
        print(f"\n  ✅ lmstudio (localhost:1234)")
        if args.query:
            models = [m for m in models if args.query.lower() in m.id.lower()]
        _print_models(models, "  ")
    except Exception as e:
        print(f"\n  ❌ lmstudio: {e}")

    return 0


def cmd_list(args: argparse.Namespace) -> int:
    registry = NodeRegistry()
    if args.category:
        by_cat = registry.list_by_category()
        if args.category in by_cat:
            print(f"\nNodes in category '{args.category}':")
            for n in by_cat[args.category]:
                info = registry.get_node_info(n)
                desc = f" — {info['description'][:60]}" if info else ""
                print(f"  - {n}{desc}")
        else:
            print(f"No nodes found in category '{args.category}'")
            return 1
    else:
        by_cat = registry.list_by_category()
        for cat, nodes in sorted(by_cat.items()):
            print(f"\n{cat} ({len(nodes)}):")
            for n in nodes:
                print(f"  - {n}")
    return 0


async def cmd_chat(args: argparse.Namespace) -> int:
    registry = ProviderRegistry.get_instance()

    # Auto-register default providers
    try:
        registry.register("ollama", OllamaProvider())
    except Exception:
        pass

    provider = registry.get(args.provider)
    if provider is None:
        print(f"Provider '{args.provider}' not found", file=sys.stderr)
        return 1

    model = args.model
    print(f"Chat with {args.provider}" + (f"/{model}" if model else ""))
    print("Type /exit to quit\n")

    messages: list = []

    while True:
        try:
            user_input = input("> ")
        except (EOFError, KeyboardInterrupt):
            print()
            break

        if user_input.strip() == "/exit":
            break

        from gnawbone.core.providers.message import ChatMessage

        messages.append(ChatMessage.user(user_input))

        print("  ", end="", flush=True)
        full = ""
        async for chunk in provider.chat_stream(messages, model=model):
            if chunk.content:
                print(chunk.content, end="", flush=True)
                full += chunk.content
            if chunk.done:
                print()
                break

        messages.append(ChatMessage.assistant(full))

    return 0


def cmd_webflow(args: argparse.Namespace) -> int:
    from gnawbone.webflows.manager import WebflowManager

    path = Path(args.file)
    if not path.exists():
        print(f"File not found: {path}", file=sys.stderr)
        return 1

    manager = WebflowManager()
    config = manager.load(path)
    html = manager.render(config)

    if args.output:
        Path(args.output).write_text(html)
        print(f"Webflow rendered to {args.output}")
    else:
        print(html)

    return 0


def cmd_serve(args: argparse.Namespace) -> int:
    from gnawbone.api.rest import serve as rest_serve
    from gnawbone.api.python import Gnawbone

    gb = Gnawbone()
    print(f"Starting Gnawbone API server on {args.host}:{args.port}")
    rest_serve(gb, host=args.host, port=args.port)
    return 0


async def main_async() -> int:
    parser = build_parser()
    args = parser.parse_args()

    if args.command == "run":
        return cmd_run(args)
    elif args.command == "discover":
        return await cmd_discover(args)
    elif args.command == "list":
        return cmd_list(args)
    elif args.command == "chat":
        return await cmd_chat(args)
    elif args.command == "webflow":
        return cmd_webflow(args)
    elif args.command == "serve":
        return cmd_serve(args)
    else:
        parser.print_help()
        return 1


def main() -> int:
    import asyncio
    return asyncio.run(main_async())


if __name__ == "__main__":
    sys.exit(main())
