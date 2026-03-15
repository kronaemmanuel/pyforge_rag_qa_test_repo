# Forms and User Input

Many games need menus, settings screens, and in-game forms where the player types text, toggles options, or selects values from a list. PyForge provides a set of input widgets and layout containers designed for exactly this purpose.

## TextInput Widget

The `TextInput` widget gives you a single-line text field with cursor, selection, and clipboard support.

```python
from pyforge.ui import TextInput

name_field = TextInput(
    x=20, y=60,
    width=260,
    placeholder="Enter your name...",
    max_length=24,
    font_size=16,
)
```

### Key Properties

| Property | Description |
|----------|-------------|
| `text` | The current string value. |
| `placeholder` | Grey hint text shown when the field is empty. |
| `max_length` | Maximum number of characters allowed. |
| `password_mode` | When `True`, characters are replaced with dots. |
| `read_only` | Prevents editing but still allows selection and copying. |
| `caret_color` | Color of the blinking insertion cursor. |

### Responding to Text Changes

You can react every time the content changes or wait until the user presses Enter:

```python
def on_text_changed(new_text):
    print("Typing:", new_text)

def on_submit(text):
    print("Submitted:", text)

name_field.on_text_changed.connect(on_text_changed)
name_field.on_submit.connect(on_submit)
```

For multi-line input, use `TextArea` instead. It shares the same API but adds line wrapping and vertical scrolling.

## Button Click Handlers

Buttons are the primary way to trigger actions. At its simplest:

```python
from pyforge.ui import Button

save_btn = Button(text="Save", width=120, height=36)
save_btn.on_click.connect(lambda event: save_game())
```

### Button States

A button cycles through visual states automatically: `normal`, `hovered`, `pressed`, and `disabled`. You can supply a different style for each:

```python
from pyforge.ui import Style, Color

save_btn.set_state_style("normal", Style(background_color=Color(0.3, 0.3, 0.35)))
save_btn.set_state_style("hovered", Style(background_color=Color(0.4, 0.4, 0.45)))
save_btn.set_state_style("pressed", Style(background_color=Color(0.2, 0.2, 0.25)))
save_btn.set_state_style("disabled", Style(background_color=Color(0.15, 0.15, 0.15), text_color=Color.GREY))
```

### Icon Buttons

For toolbar-style buttons, pass a sprite reference:

```python
mute_btn = Button(icon="icon_speaker_off", width=36, height=36, tooltip="Mute")
```

## Building a Settings Menu

A typical settings screen combines labels, sliders, toggles, and dropdowns inside a scrollable panel. Here is a condensed example:

```python
from pyforge.ui import Panel, Label, Slider, Toggle, Dropdown, VBoxLayout

settings_panel = Panel(x=100, y=80, width=500, height=400)
layout = VBoxLayout(spacing=12, padding=16)
settings_panel.set_layout(layout)

# --- Volume ---
settings_panel.add_child(Label(text="Master Volume"))
volume_slider = Slider(min=0.0, max=1.0, value=0.8, step=0.05)
volume_slider.on_value_changed.connect(lambda v: AudioManager.set_master_volume(v))
settings_panel.add_child(volume_slider)

# --- Fullscreen ---
settings_panel.add_child(Label(text="Fullscreen"))
fs_toggle = Toggle(checked=game.is_fullscreen)
fs_toggle.on_toggled.connect(lambda checked: game.set_fullscreen(checked))
settings_panel.add_child(fs_toggle)

# --- Resolution ---
settings_panel.add_child(Label(text="Resolution"))
res_dropdown = Dropdown(options=["1280x720", "1920x1080", "2560x1440"])
res_dropdown.selected = "1920x1080"
res_dropdown.on_selection_changed.connect(lambda val: game.set_resolution(val))
settings_panel.add_child(res_dropdown)
```

The `VBoxLayout` stacks children vertically with the specified spacing. Its counterpart, `HBoxLayout`, arranges children in a horizontal row.

## Form Validation Patterns

PyForge does not impose a particular validation framework, but the following pattern works well for most games:

```python
from pyforge.ui import TextInput, Label, Color

class ValidatedField:
    """Wraps a TextInput with inline validation feedback."""

    def __init__(self, field: TextInput, error_label: Label, rules: list):
        self.field = field
        self.error_label = error_label
        self.rules = rules  # list of (callable, error_message) tuples
        self.field.on_text_changed.connect(self._validate)

    def _validate(self, text: str):
        for check, message in self.rules:
            if not check(text):
                self.error_label.text = message
                self.error_label.style.text_color = Color(1.0, 0.3, 0.3)
                return False
        self.error_label.text = ""
        return True

    @property
    def is_valid(self) -> bool:
        return self._validate(self.field.text)
```

Usage:

```python
name_input = TextInput(placeholder="Character name")
name_error = Label(text="", font_size=12)

validated_name = ValidatedField(name_input, name_error, rules=[
    (lambda t: len(t) >= 3, "Name must be at least 3 characters."),
    (lambda t: t.isalnum(), "Only letters and numbers are allowed."),
])
```

### Validating on Submit

If you prefer to validate only when the user presses a submit button rather than on every keystroke, skip the `on_text_changed` connection and call `is_valid` inside your button handler:

```python
def on_create_pressed(event):
    if not validated_name.is_valid:
        return
    create_character(name_input.text)

create_btn = Button(text="Create", on_click=on_create_pressed)
```

## Panel Layouts

Panels are the main building block for grouping and positioning form elements. PyForge supports several layout managers:

### VBoxLayout and HBoxLayout

Stack children vertically or horizontally:

```python
from pyforge.ui import VBoxLayout, HBoxLayout

column = VBoxLayout(spacing=8, padding=12)
row = HBoxLayout(spacing=8, padding=12)
```

### GridLayout

Arrange children in a fixed-column grid:

```python
from pyforge.ui import GridLayout

grid = GridLayout(columns=3, row_spacing=6, col_spacing=6)
panel.set_layout(grid)
```

### Nested Layouts

You can nest panels with different layouts to achieve complex forms:

```python
outer = Panel(width=600, height=400)
outer.set_layout(VBoxLayout(spacing=16, padding=20))

row1 = Panel()
row1.set_layout(HBoxLayout(spacing=8))
row1.add_child(Label(text="Nickname:"))
row1.add_child(TextInput(placeholder="..."))

row2 = Panel()
row2.set_layout(HBoxLayout(spacing=8))
row2.add_child(Label(text="Email:"))
row2.add_child(TextInput(placeholder="..."))

outer.add_child(row1)
outer.add_child(row2)
```

### Scroll Containers

When a form is taller than the available space, wrap it in a `ScrollPanel`:

```python
from pyforge.ui import ScrollPanel

scroll = ScrollPanel(width=500, height=350, scroll_direction="vertical")
scroll.set_layout(VBoxLayout(spacing=10))

for i in range(30):
    scroll.add_child(Label(text=f"Item {i}"))
```

The `ScrollPanel` supports mouse-wheel scrolling, touch drag, and optional scroll-bar styling.

## Keyboard Navigation

For gamepad and keyboard-driven menus, enable focus traversal on your form container:

```python
settings_panel.enable_focus_traversal(wrap=True)
```

With this enabled, pressing Tab (or the gamepad D-pad) cycles focus through all focusable children in order. Set `wrap=True` to loop from the last element back to the first. You can also define explicit focus neighbours:

```python
name_field.focus_neighbours = {
    "down": volume_slider,
    "right": save_btn,
}
```

This is especially useful for non-linear layouts where the default traversal order does not match the visual arrangement.
