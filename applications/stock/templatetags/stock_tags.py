from django import template
register = template.Library()

@register.filter
def abs(value):
    try:
        return __builtins__['abs'](value) if isinstance(__builtins__, dict) else __import__('builtins').abs(value)
    except:
        import builtins
        return builtins.abs(value)
