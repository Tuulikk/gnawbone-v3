import json
import sys
from pathlib import Path

ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT))

from gnawbone.core.nodes.registry import NodeRegistry
from gnawbone.core.flowchain.executor import FlowchainExecutor
from gnawbone.core.types import FlowchainConfig, FlowchainStep


def test_discover_builtin_nodes():
    registry = NodeRegistry()
    nodes = registry.list_nodes()
    assert "builtin.echo" in nodes, f"echo not found in {nodes}"
    assert "builtin.logic.if_else" in nodes, f"if_else not found in {nodes}"
    print(f"  Discovered nodes: {nodes}")
    print(f"  By category: {registry.list_by_category()}")


def test_execute_echo():
    registry = NodeRegistry()
    result = registry.execute_node("builtin.echo", {"message": "hello"})
    assert result == {"message": "hello"}, f"Expected hello, got {result}"
    print(f"  Echo result: {result}")


def test_execute_if_else_true():
    registry = NodeRegistry()
    result = registry.execute_node(
        "builtin.logic.if_else",
        {"condition": True, "if_true": {"label": "YES"}, "if_false": {"label": "NO"}},
    )
    assert result["branch"] == "if_true", f"Expected if_true, got {result['branch']}"
    assert result["result"]["label"] == "YES"
    print(f"  If/else (true): {result}")


def test_execute_if_else_false():
    registry = NodeRegistry()
    result = registry.execute_node(
        "builtin.logic.if_else",
        {"condition": False, "if_true": {"label": "YES"}, "if_false": {"label": "NO"}},
    )
    assert result["branch"] == "if_false"
    assert result["result"]["label"] == "NO"
    print(f"  If/else (false): {result}")


def test_execute_map_fields():
    registry = NodeRegistry()
    result = registry.execute_node(
        "builtin.data.map",
        {"source": {"a": 1, "b": 2}, "mapping": {"x": "a", "y": "b"}},
    )
    assert result["mapped"]["x"] == 1
    assert result["mapped"]["y"] == 2
    print(f"  Map fields: {result}")


def test_node_not_found():
    registry = NodeRegistry()
    try:
        registry.execute_node("nonexistent.node", {})
        assert False, "Should have raised"
    except RuntimeError as e:
        print(f"  Expected error: {e}")


def test_simple_flowchain():
    registry = NodeRegistry()
    executor = FlowchainExecutor(node_registry=registry)

    config = FlowchainConfig(
        name="test",
        flowchain=[
            FlowchainStep(node="builtin.echo", data={"message": "hello"}, id="step1"),
        ],
    )

    result = executor.execute(config)
    assert result.success, f"Expected success, got {result.status}: {result.error}"
    assert result.data["message"] == "hello"
    print(f"  Flowchain result: {result.data}")


def test_multi_step_flowchain():
    registry = NodeRegistry()
    executor = FlowchainExecutor(node_registry=registry)

    config = FlowchainConfig(
        name="test_multi",
        flowchain=[
            FlowchainStep(node="builtin.echo", data={"value": 10}, id="step1"),
            FlowchainStep(
                node="builtin.echo",
                data={"result": "$prev.value"},
                id="step2",
            ),
        ],
    )

    result = executor.execute(config)
    assert result.success, f"Expected success, got {result.error}"
    assert result.data["result"] == 10, f"Expected 10, got {result.data}"
    print(f"  Multi-step result: {result.data}")


def test_flowchain_with_logic():
    registry = NodeRegistry()
    executor = FlowchainExecutor(node_registry=registry)

    config = FlowchainConfig(
        name="test_logic",
        flowchain=[
            FlowchainStep(node="builtin.echo", data={"score": 85}, id="input"),
            FlowchainStep(
                node="builtin.logic.if_else",
                data={
                    "condition": "$prev.score > 50",
                    "if_true": {"label": "PASS"},
                    "if_false": {"label": "FAIL"},
                },
                id="decision",
            ),
        ],
    )

    result = executor.execute(config)
    assert result.success, f"Expected success, got {result.error}"
    assert result.data["branch"] == "if_true"
    print(f"  Logic flowchain: {result.data}")


def test_flowchain_from_json():
    demo_dir = Path(__file__).parent.parent / "demo_flowchains"
    json_path = demo_dir / "demo_1_hello.json"
    assert json_path.exists()

    with open(json_path) as f:
        raw = json.load(f)

    config = FlowchainConfig(
        name=raw["name"],
        description=raw.get("description"),
        flowchain=[FlowchainStep(**s) for s in raw["flowchain"]],
    )

    registry = NodeRegistry()
    executor = FlowchainExecutor(node_registry=registry)
    result = executor.execute(config)

    assert result.success, f"Expected success, got {result.error}"
    assert "Hello" in str(result.data)
    print(f"  JSON flowchain result: {result.data}")
    print(f"  Execution time: {result.execution_time:.3f}s")


def test_foundation_nodes():
    registry = NodeRegistry()
    executor = FlowchainExecutor(node_registry=registry)

    config = FlowchainConfig(
        name="test_foundation",
        foundation=[
            FlowchainStep(
                node="builtin.echo",
                data={"initialized": True},
                id="init",
            ),
        ],
        flowchain=[
            FlowchainStep(
                node="builtin.echo",
                data={"status": "$foundation.init.initialized"},
                id="check",
            ),
        ],
    )

    result = executor.execute(config, return_global_data=True)
    assert result.success, f"Expected success, got {result.error}"
    assert result.data["status"] is True
    print(f"  Foundation result: {result.data}")
    print(f"  Foundation data: {result.foundation_data}")


def test_flowchain_from_demo_2():
    demo_dir = Path(__file__).parent.parent / "demo_flowchains"
    json_path = demo_dir / "demo_2_logic.json"
    assert json_path.exists()

    with open(json_path) as f:
        raw = json.load(f)

    config = FlowchainConfig(
        name=raw["name"],
        description=raw.get("description"),
        flowchain=[FlowchainStep(**s) for s in raw["flowchain"]],
    )

    registry = NodeRegistry()
    executor = FlowchainExecutor(node_registry=registry)
    result = executor.execute(config)

    assert result.success, f"Expected success, got {result.error}"
    print(f"  Demo 2 result: {result.data}")
    print(f"  Execution time: {result.execution_time:.3f}s")


if __name__ == "__main__":
    tests = [
        test_discover_builtin_nodes,
        test_execute_echo,
        test_execute_if_else_true,
        test_execute_if_else_false,
        test_execute_map_fields,
        test_node_not_found,
        test_simple_flowchain,
        test_multi_step_flowchain,
        test_flowchain_with_logic,
        test_flowchain_from_json,
        test_foundation_nodes,
        test_flowchain_from_demo_2,
    ]

    passed = 0
    failed = 0

    for test in tests:
        name = test.__name__
        try:
            print(f"\n{'='*60}")
            print(f"  {name}")
            print(f"{'='*60}")
            test()
            print(f"  ✅ PASS")
            passed += 1
        except Exception as e:
            print(f"  ❌ FAIL: {e}")
            import traceback
            traceback.print_exc()
            failed += 1

    print(f"\n{'='*60}")
    print(f"  Results: {passed} passed, {failed} failed")
    print(f"{'='*60}")

    sys.exit(1 if failed > 0 else 0)
