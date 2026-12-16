import markdown as md
import nh3
from django import template
from django.utils.safestring import mark_safe

register = template.Library()


@register.filter
def markdown(text):
    """Render Markdown to safe HTML (scripts and event handlers stripped)."""
    html = md.markdown(text or "", extensions=["fenced_code", "tables", "sane_lists"])
    return mark_safe(nh3.clean(html, link_rel="noopener noreferrer"))


@register.filter
def get(d, key):
    return d.get(key) if hasattr(d, "get") else None
