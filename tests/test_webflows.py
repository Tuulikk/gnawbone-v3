import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from gnawbone.webflows.schema import (
    AreaConfig,
    BackendConfig,
    ComponentConfig,
    LayoutConfig,
    WebflowConfig,
)
from gnawbone.webflows.layout import LayoutEngine
from gnawbone.webflows.components import (
    BaseComponent,
    ChatDisplay,
    ChatInput,
    ModelSelector,
    MetricCard,
    MarkdownView,
)
from gnawbone.webflows.manager import WebflowManager


class TestSchema:
    def test_create_webflow_config(self):
        config = WebflowConfig(
            meta={"title": "Test"},
            layout=LayoutConfig(template="one_column"),
        )
        assert config.meta["title"] == "Test"
        assert config.layout.template == "one_column"

    def test_area_with_components(self):
        comp = ComponentConfig(type="chat_display", id="chat1")
        area = AreaConfig(components=[comp])
        assert len(area.components) == 1
        assert area.components[0].type == "chat_display"


class TestLayoutEngine:
    def test_render_one_column(self):
        engine = LayoutEngine()
        layout = LayoutConfig(
            template="one_column",
            areas={
                "main": AreaConfig(
                    components=[ComponentConfig(type="text", id="t1", config={"content": "Hello"})]
                )
            },
        )
        html = engine.render(layout)
        assert "Hello" in html

    def test_render_two_column(self):
        engine = LayoutEngine()
        layout = LayoutConfig(
            template="two_column",
            areas={
                "sidebar": AreaConfig(
                    components=[ComponentConfig(type="model_selector", id="ms1")]
                ),
                "main": AreaConfig(
                    components=[ComponentConfig(type="chat_display", id="cd1")]
                ),
            },
        )
        html = engine.render(layout)
        assert "wf-sidebar" in html
        assert "wf-main" in html

    def test_render_full_page(self):
        engine = LayoutEngine()
        layout = LayoutConfig(template="one_column")
        page = engine.render_full_page(layout, title="Test Page")
        assert "<!DOCTYPE html>" in page
        assert "<title>Test Page</title>" in page

    def test_css_generation(self):
        engine = LayoutEngine()
        css = engine.render_css()
        assert ".webflow" in css
        assert ".wf-chat-display" in css


class TestComponents:
    def test_chat_display(self):
        comp = ChatDisplay()
        html = comp.render({"messages": [{"role": "user", "content": "hello"}]})
        assert "hello" in html
        assert "wf-msg-user" in html

    def test_chat_display_empty(self):
        comp = ChatDisplay()
        html = comp.render({"placeholder": "Start chatting"})
        assert "Start chatting" in html

    def test_chat_input(self):
        comp = ChatInput()
        html = comp.render()
        assert "textarea" in html
        assert "Send" in html

    def test_model_selector(self):
        comp = ModelSelector()
        html = comp.render({"models": [{"id": "llama3.2", "name": "Llama 3.2"}]})
        assert "llama3.2" in html

    def test_metric_card(self):
        comp = MetricCard()
        html = comp.render({"value": "42", "label": "Models"})
        assert "42" in html
        assert "Models" in html

    def test_markdown_view(self):
        comp = MarkdownView()
        html = comp.render({"content": "# Hello"})
        assert "# Hello" in html

    def test_base_component(self):
        comp = BaseComponent()
        html = comp.render()
        assert "wf-component-base" in html


class TestWebflowManager:
    def test_load_example(self):
        example = Path(__file__).parent.parent / "gnawbone" / "webflows" / "examples" / "chat.json"
        if not example.exists():
            return
        manager = WebflowManager()
        config = manager.load(example)
        title = config.meta.get("title", "")
        assert title == "Gnawbone Chat"

    def test_render_example(self):
        example = Path(__file__).parent.parent / "gnawbone" / "webflows" / "examples" / "chat.json"
        if not example.exists():
            return
        manager = WebflowManager()
        config = manager.load(example)
        context = {"models": [{"id": "llama3.2", "name": "Llama 3.2"}]}
        html = manager.render(config, context)
        assert "<!DOCTYPE html>" in html

    def test_list_empty_dir(self):
        import tempfile
        tmp = Path(tempfile.mkdtemp())
        manager = WebflowManager(webflow_dir=str(tmp))
        webflows = manager.list_webflows()
        assert webflows == []


if __name__ == "__main__":
    import inspect

    tests = [
        TestSchema,
        TestLayoutEngine,
        TestComponents,
        TestWebflowManager,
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
