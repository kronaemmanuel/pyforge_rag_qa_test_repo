# UI Widget Fundamentals

PyForge ships with a flexible, composable widget system for building game interfaces. Every on-screen element -- from a simple label to a complex inventory grid -- descends from the `Widget` base class. This guide covers the core concepts you need to start working with widgets.

## The Widget Base Class

All UI elements inherit from `pyforge.ui.Widget`. Creating one is straightforward:

```python
from pyforge.ui import Widget

root = Widget(x=0, y=0, width=400, height=300)
```

A bare `Widget` is invisible by default; it serves as a container or layout root. Concrete subclasses such as `Label`, `Image`, and `Button` add rendering behaviour on top.

### Key Properties

| Property | Type | Description |
|----------|------|-------------|
| `x`, `y` | `float` | Position relative to the parent widget's origin. |
| `width`, `height` | `float` | Dimensions in logical pixels. |
| `visible` | `bool` | When `False`, the widget and its children are skipped during drawing. |
| `enabled` | `bool` | Disabled widgets ignore input events but are still rendered. |
| `tag` | `str` | An optional identifier used for lookup with `find_by_tag`. |

## Coordinate System

PyForge uses a **top-left origin** coordinate system for UI. The point `(0, 0)` sits at the upper-left corner of the parent widget. X increases to the right and Y increases downward.

Child positions are always expressed **relative to their parent**. If a panel is placed at `(100, 50)` and you add a label at `(10, 10)` inside it, the label's screen position is `(110, 60)`.

```python
panel = Panel(x=100, y=50, width=200, height=200)
label = Label(x=10, y=10, text="Hello")
panel.add_child(label)

print(label.screen_position)  # Vec2(110, 60)
```

## Styling Widgets

Widget appearance is controlled through a `Style` object. You can assign styles at construction time or update them later.

```python
from pyforge.ui import Style

my_style = Style(
    background_color=Color(0.2, 0.2, 0.2, 0.9),
    border_color=Color.WHITE,
    border_width=2,
    corner_radius=6,
    padding=(8, 12),
    font_size=16,
    font_family="monospace",
)

panel = Panel(x=0, y=0, width=300, height=200, style=my_style)
```

Styles cascade: if a property is not set on a child, it inherits the value from its parent. Override only what you need.

### Theme Support

For consistent styling across your game, register a `Theme`:

```python
from pyforge.ui import Theme

dark_theme = Theme()
dark_theme.set("Panel", Style(background_color=Color(0.15, 0.15, 0.18)))
dark_theme.set("Label", Style(font_size=14, text_color=Color.WHITE))
dark_theme.set("Button", Style(background_color=Color(0.3, 0.3, 0.35)))

Widget.set_theme(dark_theme)
```

## Event Handling

Widgets communicate through an event system. You can register callbacks for standard input events:

### Click Events

```python
def on_start_clicked(event):
    print("Start button pressed at", event.position)

button = Button(text="Start", on_click=on_start_clicked)
```

The `event` object exposes `position` (screen coordinates of the click), `button` (which mouse button), and `consumed` (set to `True` to stop propagation).

### Hover Events

```python
def on_hover_enter(event):
    self.style.background_color = Color.YELLOW

def on_hover_exit(event):
    self.style.background_color = Color.WHITE

widget.on_hover_enter = on_hover_enter
widget.on_hover_exit = on_hover_exit
```

### Focus Events

Focus determines which widget receives keyboard input. Only one widget holds focus at a time.

```python
text_input = TextInput(placeholder="Name...")
text_input.request_focus()

def on_focus_gained(event):
    text_input.style.border_color = Color.CYAN

text_input.on_focus_gained = on_focus_gained
```

You can move focus programmatically with `Widget.focus_next()` and `Widget.focus_previous()`, which follow the tab order.

## Adding and Managing Children

Widgets form a tree. Use `add_child` to build your hierarchy:

```python
root = Panel(x=0, y=0, width=800, height=600)

header = Label(x=10, y=10, text="Inventory")
root.add_child(header)

grid = GridLayout(x=10, y=40, columns=5, cell_size=(64, 64))
root.add_child(grid)

for item in player.inventory:
    grid.add_child(ItemSlot(item=item))
```

Other useful methods:

- `remove_child(widget)` -- detach a child.
- `remove_all_children()` -- clear the container.
- `find_by_tag(tag)` -- recursively search for a descendant by tag string.
- `children` -- read-only list of current children.

## Z-Ordering

By default, children are drawn in the order they were added (later children render on top). You can override this with the `z_index` property:

```python
tooltip = Label(text="Rare Sword", z_index=100)
panel = Panel(z_index=0)
```

Higher `z_index` values render on top. Widgets sharing the same `z_index` fall back to insertion order. Z-ordering is **local to a parent** -- a child's `z_index` only competes with its siblings, not with widgets in other branches of the tree.

To force a widget above everything else in the entire UI, attach it directly to the `UIRoot` and give it a high `z_index`:

```python
UIRoot.instance().add_child(tooltip, z_index=9999)
```

## Putting It All Together

Here is a minimal example that creates a styled panel with a title and a close button:

```python
from pyforge.ui import Panel, Label, Button, Style, Color

panel = Panel(
    x=200, y=100, width=300, height=180,
    style=Style(background_color=Color(0.1, 0.1, 0.12), corner_radius=8),
)

title = Label(x=12, y=8, text="Welcome", style=Style(font_size=20))
panel.add_child(title)

close_btn = Button(
    x=250, y=8, width=40, height=24,
    text="X",
    on_click=lambda e: panel.set_visible(False),
)
panel.add_child(close_btn)

UIRoot.instance().add_child(panel)
```

With these fundamentals in hand, you are ready to explore more advanced topics such as layout managers, animations, and data-bound widgets.
