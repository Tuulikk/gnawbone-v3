from __future__ import annotations

from typing import Any


class BaseComponent:
    component_type: str = "base"

    def __init__(self, config: dict[str, Any] | None = None):
        self.config = config or {}

    def render(self, context: dict[str, Any] | None = None) -> str:
        return f'<div class="wf-component-{self.component_type}"></div>'

    def to_html(self, **kwargs: Any) -> str:
        return self.render(kwargs)


class ChatDisplay(BaseComponent):
    component_type = "chat_display"

    def render(self, context: dict[str, Any] | None = None) -> str:
        ctx = context or {}
        messages = ctx.get("messages", [])
        msg_html = "\n".join(
            f'<div class="wf-msg wf-msg-{m.get("role", "user")}">'
            f'<div class="wf-msg-content">{m.get("content", "")}</div>'
            f"</div>"
            for m in messages
        )
        placeholder = ctx.get("placeholder", "")
        return f"""<div class="wf-chat-display">
  <div class="wf-messages">{msg_html}</div>
  {f'<div class="wf-placeholder">{placeholder}</div>' if placeholder and not msg_html else ''}
</div>"""


class ChatInput(BaseComponent):
    component_type = "chat_input"

    def render(self, context: dict[str, Any] | None = None) -> str:
        placeholder = (context or {}).get("placeholder", "Type a message...")
        return f"""<div class="wf-chat-input">
  <textarea placeholder="{placeholder}"></textarea>
  <button>Send</button>
</div>"""


class ModelSelector(BaseComponent):
    component_type = "model_selector"

    def render(self, context: dict[str, Any] | None = None) -> str:
        ctx = context or {}
        models = ctx.get("models", [])
        options = "\n".join(
            f'<option value="{m.get("id", m)}">{m.get("name", m)}</option>'
            for m in models
        )
        selected = ctx.get("selected", "")
        return f"""<select class="wf-model-selector">
  <option value="">Select model...</option>
  {options}
</select>"""


class MetricCard(BaseComponent):
    component_type = "metric_card"

    def render(self, context: dict[str, Any] | None = None) -> str:
        ctx = context or {}
        value = ctx.get("value", "")
        label = ctx.get("label", "")
        return f"""<div class="wf-metric-card">
  <div class="wf-metric-value">{value}</div>
  <div class="wf-metric-label">{label}</div>
</div>"""


class MarkdownView(BaseComponent):
    component_type = "markdown"

    def render(self, context: dict[str, Any] | None = None) -> str:
        content = (context or {}).get("content", "")
        return f'<div class="wf-markdown">{content}</div>'
