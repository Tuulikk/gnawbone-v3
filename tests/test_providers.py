import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from gnawbone.core.providers.message import (
    ChatMessage,
    ChatResponse,
    ModelCategory,
    ModelInfo,
    Role,
    StreamChunk,
)
from gnawbone.core.providers.base import BaseProvider, ProviderCapabilities


class TestChatMessage:
    def test_user_message(self):
        msg = ChatMessage.user("hello")
        assert msg.role == Role.USER
        assert msg.content == "hello"

    def test_system_message(self):
        msg = ChatMessage.system("be helpful")
        assert msg.role == Role.SYSTEM
        assert msg.content == "be helpful"

    def test_to_dict(self):
        msg = ChatMessage.user("test")
        d = msg.to_dict()
        assert d["role"] == "user"
        assert d["content"] == "test"

    def test_to_dict_with_tool_calls(self):
        msg = ChatMessage.assistant()
        msg.tool_calls = [{"id": "call_1", "type": "function"}]
        d = msg.to_dict()
        assert "tool_calls" in d


class TestChatResponse:
    def test_basic_response(self):
        r = ChatResponse(content="Hello!")
        assert r.content == "Hello!"
        assert r.text == "Hello!"

    def test_with_tokens(self):
        r = ChatResponse(
            content="Hi", input_tokens=10, output_tokens=5
        )
        assert r.input_tokens == 10
        assert r.output_tokens == 5

    def test_with_tool_calls(self):
        r = ChatResponse(
            content="",
            tool_calls=[{"name": "calculate", "arguments": '{"x":1}'}],
        )
        assert len(r.tool_calls) == 1


class TestModelInfo:
    def test_create(self):
        m = ModelInfo(
            id="gpt-4o", provider="openai", name="GPT-4o"
        )
        assert m.id == "gpt-4o"
        assert m.provider == "openai"


class TestEnumValues:
    def test_model_categories(self):
        assert ModelCategory.GENERAL.value == "general"
        assert ModelCategory.CODE.value == "code"
        assert ModelCategory.VISION.value == "vision"

    def test_role_values(self):
        assert Role.USER.value == "user"
        assert Role.ASSISTANT.value == "assistant"
        assert Role.SYSTEM.value == "system"
        assert Role.TOOL.value == "tool"


class TestProviderCapabilities:
    def test_defaults(self):
        c = ProviderCapabilities()
        assert c.streaming is False
        assert c.tools is False

    def test_custom(self):
        c = ProviderCapabilities(streaming=True, tools=True)
        assert c.streaming is True
        assert c.tools is True


class TestProviderRegistry:
    def test_import(self):
        from gnawbone.core.providers.registry import ProviderRegistry
        assert ProviderRegistry is not None


class TestDiscoveryImports:
    def test_models_dev_import(self):
        from gnawbone.core.providers.discovery.models_dev import (
            ModelsDevDiscovery,
        )
        assert ModelsDevDiscovery is not None

    def test_selector_import(self):
        from gnawbone.core.providers.discovery.selector import (
            ModelFilter,
            ModelSelection,
            ModelSelector,
        )
        assert ModelFilter is not None
        assert ModelSelection is not None
        assert ModelSelector is not None


class TestOllamaProvider:
    def test_import(self):
        from gnawbone.core.providers.ollama import OllamaProvider
        assert OllamaProvider is not None

    def test_default_config(self):
        from gnawbone.core.providers.ollama import OllamaProvider
        p = OllamaProvider()
        assert p.name == "ollama"
        assert p.base_url == "http://localhost:11434"
        assert p.capabilities.streaming is True


class TestOpenAIProvider:
    def test_import(self):
        from gnawbone.core.providers.openai import OpenAIProvider
        assert OpenAIProvider is not None

    def test_default_config(self):
        from gnawbone.core.providers.openai import OpenAIProvider
        p = OpenAIProvider(name="test", base_url="http://test/v1", api_key="key")
        assert p.name == "test"
        assert p.base_url == "http://test/v1"

    def test_factory_lmstudio(self):
        from gnawbone.core.providers.openai import create_lmstudio_provider
        p = create_lmstudio_provider("http://localhost:1234")
        assert p.name == "lmstudio"
        assert "1234" in p.base_url

    def test_factory_custom(self):
        from gnawbone.core.providers.openai import create_custom_openai_provider
        p = create_custom_openai_provider(
            name="zai",
            base_url="https://api.z.ai/api/coding/paas/v4",
            api_key="test-key",
            default_model="GLM-4.6",
        )
        assert p.name == "zai"
        assert p.default_model == "GLM-4.6"


class TestModelSelector:
    def test_select(self):
        from gnawbone.core.providers.discovery.selector import (
            ModelSelector,
        )
        sel = ModelSelector()
        s = sel.select("ollama", "llama3.2")
        assert s.full_id == "ollama/llama3.2"
        assert sel.current is not None

    def test_filter_by_provider(self):
        from gnawbone.core.providers.discovery.selector import (
            ModelFilter,
            ModelSelector,
        )
        from gnawbone.core.providers.message import ModelInfo

        models = [
            ModelInfo(id="a", provider="ollama", name="A"),
            ModelInfo(id="b", provider="openai", name="B"),
        ]
        sel = ModelSelector()
        result = sel.filter_models(
            models, ModelFilter(providers=["ollama"])
        )
        assert len(result) == 1
        assert result[0].provider == "ollama"

    def test_filter_by_query(self):
        from gnawbone.core.providers.discovery.selector import (
            ModelFilter,
            ModelSelector,
        )
        from gnawbone.core.providers.message import ModelInfo

        models = [
            ModelInfo(id="llama3.2", provider="ollama", name="llama3.2"),
            ModelInfo(id="gpt-4o", provider="openai", name="GPT-4o"),
        ]
        sel = ModelSelector()
        result = sel.filter_models(
            models, ModelFilter(query="llama")
        )
        assert len(result) == 1


if __name__ == "__main__":
    import inspect

    tests = [
        TestChatMessage,
        TestChatResponse,
        TestModelInfo,
        TestEnumValues,
        TestProviderCapabilities,
        TestProviderRegistry,
        TestDiscoveryImports,
        TestOllamaProvider,
        TestOpenAIProvider,
        TestModelSelector,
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
