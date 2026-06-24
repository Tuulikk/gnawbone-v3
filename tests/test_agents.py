import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from gnawbone.core.agents.tools.base import Tool, ToolRegistry, ToolResult, ToolParameter, ToolParameterType
from gnawbone.core.agents.tools.builtin import register_builtin_tools, BUILTIN_TOOLS
from gnawbone.core.agents.tools.files import FileTools, register_file_tools
from gnawbone.core.agents.tools.nodes import NodeToolBridge, register_node_tools
from gnawbone.core.agents.session import Conversation
from gnawbone.core.agents.planner import Plan, PlanStep, PlanExecutor, StepStatus
from gnawbone.core.agents.agent import AgentConfig, Agent
from gnawbone.core.nodes.registry import NodeRegistry


class TestTool:
    def test_create_and_execute(self):
        def my_func(x: int) -> ToolResult:
            return ToolResult.ok(str(x * 2), {"result": x * 2})

        t = Tool(
            name="double",
            description="Double a number",
            function=my_func,
            parameters=[ToolParameter(name="x", type=ToolParameterType.INTEGER)],
        )
        result = t.execute(x=5)
        assert result.success
        assert result.output == "10"

    def test_to_openai_tool(self):
        t = BUILTIN_TOOLS[0]
        oai = t.to_openai_tool()
        assert oai["type"] == "function"
        assert oai["function"]["name"] == "calculate"

    def test_execute_failure(self):
        def failing() -> ToolResult:
            raise ValueError("oops")

        t = Tool(name="fail", description="fails", function=failing)
        result = t.execute()
        assert not result.success
        assert "oops" in result.error


class TestToolRegistry:
    def test_register_and_get(self):
        reg = ToolRegistry()
        reg.register_multiple(BUILTIN_TOOLS)
        assert reg.has("calculate")
        assert reg.get("calculate") is not None
        assert len(reg.list_tools()) == 4

    def test_to_openai_tools(self):
        reg = ToolRegistry()
        reg.register_multiple(BUILTIN_TOOLS)
        tools = reg.to_openai_tools()
        assert len(tools) == 4
        assert all(t["type"] == "function" for t in tools)


class TestBuiltinTools:
    def test_calculate(self):
        from gnawbone.core.agents.tools.builtin import tool_calculate
        result = tool_calculate("15 * 7 + 23")
        assert result.success
        assert result.data["result"] == 128

    def test_get_time(self):
        from gnawbone.core.agents.tools.builtin import tool_get_time
        result = tool_get_time()
        assert result.success
        assert result.data["timestamp"]

    def test_transform_uppercase(self):
        from gnawbone.core.agents.tools.builtin import tool_transform_text
        result = tool_transform_text("hello", "uppercase")
        assert result.success
        assert result.data["transformed"] == "HELLO"

    def test_transform_reverse(self):
        from gnawbone.core.agents.tools.builtin import tool_transform_text
        result = tool_transform_text("abc", "reverse")
        assert result.success
        assert result.data["transformed"] == "cba"

    def test_unknown_operation(self):
        from gnawbone.core.agents.tools.builtin import tool_transform_text
        result = tool_transform_text("hello", "nonexistent")
        assert not result.success


class TestFileTools:
    def test_write_and_read(self):
        import tempfile
        tmp = Path(tempfile.mkdtemp())
        ft = FileTools(workspace=str(tmp))
        result = ft.tool_write("test.txt", "hello world")
        assert result.success
        assert (tmp / "test.txt").exists()

        result = ft.tool_read("test.txt")
        assert result.success
        assert result.output == "hello world"

    def test_path_traversal_blocked(self):
        ft = FileTools(workspace="/tmp")
        result = ft.tool_read("/etc/passwd")
        assert not result.success

    def test_list(self):
        import tempfile
        tmp = Path(tempfile.mkdtemp())
        (tmp / "a.txt").write_text("a")
        (tmp / "b.py").write_text("b")
        ft = FileTools(workspace=str(tmp))
        result = ft.tool_list()
        assert result.success
        assert result.data["count"] == 2

    def test_search(self):
        import tempfile
        tmp = Path(tempfile.mkdtemp())
        (tmp / "test.py").write_text("def hello(): pass")
        ft = FileTools(workspace=str(tmp))
        result = ft.tool_search("hello")
        assert result.success
        assert result.data["count"] >= 1


class TestNodeToolBridge:
    def test_echo_node(self):
        nr = NodeRegistry()
        bridge = NodeToolBridge(node_registry=nr)
        result = bridge.tool_run_node("builtin.echo", '{"msg": "hi"}')
        assert result.success
        assert '"hi"' in result.output


class TestConversation:
    def test_add_messages(self):
        conv = Conversation()
        conv.add_user("hello")
        conv.add_assistant("hi there")
        assert len(conv) == 2

    def test_system_prompt(self):
        conv = Conversation()
        conv.add_system("be helpful")
        assert conv.messages[0].role.value == "system"

    def test_trim(self):
        conv = Conversation(max_messages=3)
        for i in range(5):
            conv.add_user(f"msg {i}")
            conv.add_assistant(f"resp {i}")
        assert len(conv) <= 3

    def test_to_list(self):
        conv = Conversation()
        conv.add_user("hello")
        lst = conv.to_list()
        assert lst[0]["role"] == "user"
        assert lst[0]["content"] == "hello"


class TestPlanner:
    def test_plan_execution(self):
        from gnawbone.core.agents.tools.base import Tool, ToolResult
        from gnawbone.core.agents.tools.builtin import BUILTIN_TOOLS
        reg = ToolRegistry()
        reg.register_multiple(BUILTIN_TOOLS)

        plan = Plan(
            goal="Test plan",
            steps=[
                PlanStep(id="1", description="Calculate", tool="calculate", args={"expression": "2+2"}),
            ],
        )

        executor = PlanExecutor(reg)
        result = executor.execute(plan)
        assert result.steps[0].status == StepStatus.COMPLETED

    def test_dependency_skip(self):
        reg = ToolRegistry()
        plan = Plan(
            goal="Test deps",
            steps=[
                PlanStep(id="a", description="Step A", tool="nonexistent"),
                PlanStep(id="b", description="Step B depends on A", depends_on=["a"]),
            ],
        )
        executor = PlanExecutor(reg)
        result = executor.execute(plan)
        assert result.steps[0].status == StepStatus.FAILED
        assert result.steps[1].status == StepStatus.SKIPPED


class TestAgentConfig:
    def test_default_config(self):
        cfg = AgentConfig()
        assert cfg.name == "agent"
        assert cfg.provider_name == "ollama"
        assert cfg.tools_enabled is True


if __name__ == "__main__":
    import inspect

    tests = [
        TestTool,
        TestToolRegistry,
        TestBuiltinTools,
        TestFileTools,
        TestNodeToolBridge,
        TestConversation,
        TestPlanner,
        TestAgentConfig,
    ]

    passed = 0
    failed = 0

    for cls in tests:
        obj = cls()
        methods = [m for m in dir(obj) if m.startswith("test_")]
        for method_name in methods:
            full = f"{cls.__name__}.{method_name}"
            try:
                getattr(obj, method_name)()
                print(f"  ✅ {full}")
                passed += 1
            except Exception as e:
                print(f"  ❌ {full}: {e}")
                import traceback
                traceback.print_exc()
                failed += 1

    print(f"\n  Results: {passed} passed, {failed} failed")
    sys.exit(1 if failed > 0 else 0)
