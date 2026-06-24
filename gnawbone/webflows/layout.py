from __future__ import annotations

from typing import Any

from gnawbone.webflows.schema import AreaConfig, ComponentConfig, LayoutConfig

TEMPLATES: dict[str, str] = {
    "default": """
<div class="webflow {css_classes}">
  {areas}
</div>
""",
    "one_column": """
<div class="webflow one-column {css_classes}" style="{css_vars}">
  <div class="wf-main">
    {main}
  </div>
</div>
""",
    "two_column": """
<div class="webflow two-column {css_classes}" style="{css_vars}">
  <div class="wf-sidebar">
    {sidebar}
  </div>
  <div class="wf-main">
    {main}
  </div>
</div>
""",
    "three_column": """
<div class="webflow three-column {css_classes}" style="{css_vars}">
  <div class="wf-sidebar-left">
    {sidebar_left}
  </div>
  <div class="wf-main">
    {main}
  </div>
  <div class="wf-sidebar-right">
    {sidebar_right}
  </div>
</div>
""",
}

COMPONENT_RENDERERS: dict[str, str] = {
    "chat_display": '<div class="wf-chat-display" id="{id}"><div class="wf-messages"></div></div>',
    "chat_input": '<div class="wf-chat-input" id="{id}"><textarea placeholder="Type a message..."></textarea><button>Send</button></div>',
    "model_selector": '<select class="wf-model-selector" id="{id}"><option value="">Select model...</option></select>',
    "markdown": '<div class="wf-markdown" id="{id}">{content}</div>',
    "metrics": '<div class="wf-metrics" id="{id}"><div class="wf-metric-value">{value}</div><div class="wf-metric-label">{label}</div></div>',
    "button": '<button class="wf-button" id="{id}">{label}</button>',
    "text": '<div class="wf-text" id="{id}">{content}</div>',
}

BASE_CSS = """
.webflow { font-family: system-ui, sans-serif; }
.webflow.two-column { display: grid; grid-template-columns: 280px 1fr; height: 100vh; }
.webflow.three-column { display: grid; grid-template-columns: 250px 1fr 250px; height: 100vh; }
.wf-sidebar { background: var(--sidebar-bg, #f5f5f5); padding: 1rem; overflow-y: auto; border-right: 1px solid #ddd; }
.wf-sidebar-left { background: var(--sidebar-bg, #f5f5f5); padding: 1rem; overflow-y: auto; border-right: 1px solid #ddd; }
.wf-sidebar-right { background: var(--sidebar-bg, #f5f5f5); padding: 1rem; overflow-y: auto; border-left: 1px solid #ddd; }
.wf-main { padding: 1rem; overflow-y: auto; display: flex; flex-direction: column; }
.wf-chat-display { flex: 1; overflow-y: auto; padding: 1rem; }
.wf-chat-input { border-top: 1px solid #ddd; padding: 1rem; display: flex; gap: 0.5rem; }
.wf-chat-input textarea { flex: 1; resize: none; padding: 0.5rem; border: 1px solid #ddd; border-radius: 4px; }
.wf-chat-input button { padding: 0.5rem 1rem; background: #0066cc; color: white; border: none; border-radius: 4px; cursor: pointer; }
.wf-model-selector { width: 100%; padding: 0.5rem; margin-bottom: 1rem; }
.wf-metrics { padding: 1rem; background: var(--metric-bg, #f9f9f9); border-radius: 8px; margin-bottom: 0.5rem; }
.wf-metric-value { font-size: 1.5rem; font-weight: bold; }
.wf-metric-label { font-size: 0.8rem; color: #666; }
@media (max-width: 768px) { .webflow.two-column, .webflow.three-column { grid-template-columns: 1fr; } }
"""


class LayoutEngine:
    def render(
        self,
        layout: LayoutConfig,
        context: dict[str, Any] | None = None,
    ) -> str:
        template = TEMPLATES.get(layout.template, TEMPLATES["default"])
        context = context or {}

        css_vars = "; ".join(
            f"--{k}: {v}" for k, v in layout.css_variables.items()
        ) if layout.css_variables else ""

        area_html: dict[str, str] = {}
        for area_name, area in layout.areas.items():
            area_html[area_name] = self._render_area(area, context)

        fmt_args = {
            "areas": "\n".join(area_html.values()) if area_html else "",
            "css_vars": css_vars,
            "css_classes": "",
        }
        fmt_args.update(area_html)

        # Fill missing template keys with empty strings
        import re
        placeholders = re.findall(r"\{(\w+)\}", template)
        for ph in placeholders:
            if ph not in fmt_args:
                fmt_args[ph] = ""

        return template.format(**fmt_args)

    def _render_area(
        self,
        area: AreaConfig,
        context: dict[str, Any],
    ) -> str:
        parts = []
        css = " ".join(area.css_classes)
        parts.append(f'<div class="wf-area {css}">')
        for comp in area.components:
            parts.append(self._render_component(comp, context))
        parts.append("</div>")
        return "\n".join(parts)

    def _render_component(
        self,
        comp: ComponentConfig,
        context: dict[str, Any],
    ) -> str:
        renderer = COMPONENT_RENDERERS.get(comp.type, "<div id='{id}'>{type}</div>")
        merged = {"id": comp.id or comp.type, "type": comp.type, **comp.config}
        merged.update(
            {k: v for k, v in context.items() if k in merged}
        )
        return renderer.format(**merged)

    def render_css(self) -> str:
        return BASE_CSS

    def render_full_page(
        self,
        layout: LayoutConfig,
        title: str = "Gnawbone",
        context: dict[str, Any] | None = None,
    ) -> str:
        html = self.render(layout, context)
        css = self.render_css()
        return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{title}</title>
<style>{css}</style>
</head>
<body>
{html}
</body>
</html>"""
