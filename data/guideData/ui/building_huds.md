# Building In-Game HUDs

A heads-up display (HUD) is the layer of interface elements that stays pinned to the screen while the player interacts with the game world. PyForge provides dedicated HUD utilities that handle anchoring, screen-safe margins, and automatic repositioning on resolution changes.

## The HUD Class

`pyforge.ui.HUD` is a specialized container that lives above the game viewport. It is managed by the engine's rendering pipeline and is always drawn last, on top of all scene geometry.

```python
from pyforge.ui import HUD

hud = HUD()
game.set_hud(hud)
```

Each scene can have exactly one active HUD. When you transition between scenes, you can either carry the HUD forward or swap it out.

## Anchoring Elements to Screen Edges

The most common HUD requirement is placing elements at fixed positions relative to the screen corners or edges. PyForge uses an `Anchor` enum for this:

```python
from pyforge.ui import Anchor, Label

score_label = Label(text="Score: 0", font_size=22)
hud.add(score_label, anchor=Anchor.TOP_LEFT, offset=(16, 16))

lives_display = LivesCounter(max_lives=3)
hud.add(lives_display, anchor=Anchor.TOP_RIGHT, offset=(-16, 16))
```

Available anchors:

| Anchor | Screen position |
|--------|----------------|
| `TOP_LEFT` | Upper-left corner |
| `TOP_CENTER` | Top edge, centered horizontally |
| `TOP_RIGHT` | Upper-right corner |
| `CENTER_LEFT` | Left edge, centered vertically |
| `CENTER` | Screen center |
| `CENTER_RIGHT` | Right edge, centered vertically |
| `BOTTOM_LEFT` | Lower-left corner |
| `BOTTOM_CENTER` | Bottom edge, centered horizontally |
| `BOTTOM_RIGHT` | Lower-right corner |

Offsets are measured **inward** from the anchor point, so positive X always moves right and positive Y always moves down regardless of which corner you anchor to.

## Screen-Safe Margins

Many displays (especially televisions) have overscan areas where content can be clipped. PyForge lets you define screen-safe margins so that HUD elements never enter those zones:

```python
hud.set_safe_margins(top=32, bottom=32, left=48, right=48)
```

When safe margins are active, anchor offsets are calculated from the safe boundary rather than the physical screen edge. You can query the effective safe rectangle at any time:

```python
safe_rect = hud.safe_rect  # Rect(x=48, y=32, w=..., h=...)
```

## Building a Health Bar

A health bar is one of the most recognisable HUD components. Here is a complete example using PyForge's built-in `ProgressBar` widget:

```python
from pyforge.ui import ProgressBar, Style, Color, Anchor

health_bar = ProgressBar(
    width=220,
    height=20,
    value=1.0,  # 0.0 to 1.0
    style=Style(
        background_color=Color(0.2, 0.0, 0.0),
        fill_color=Color(0.9, 0.1, 0.1),
        corner_radius=4,
        border_width=1,
        border_color=Color.WHITE,
    ),
)

hud.add(health_bar, anchor=Anchor.TOP_LEFT, offset=(16, 16))
```

To update the bar as the player takes damage:

```python
def on_player_health_changed(new_hp, max_hp):
    ratio = new_hp / max_hp
    health_bar.value = ratio

    if ratio < 0.25:
        health_bar.style.fill_color = Color(1.0, 0.2, 0.0)  # flash orange
    else:
        health_bar.style.fill_color = Color(0.9, 0.1, 0.1)

player.on_health_changed.connect(on_player_health_changed)
```

## Score Displays

Score labels commonly need animated transitions when the number changes. PyForge includes a `CounterLabel` convenience widget:

```python
from pyforge.ui import CounterLabel, Anchor

score_display = CounterLabel(
    prefix="Score: ",
    value=0,
    font_size=26,
    roll_duration=0.4,  # seconds to animate from old value to new
)

hud.add(score_display, anchor=Anchor.TOP_CENTER, offset=(0, 12))
```

When you set `score_display.value = 5000`, the label smoothly counts up from its previous value over 0.4 seconds. You can customise the easing curve:

```python
from pyforge.math import Easing

score_display.easing = Easing.EASE_OUT_CUBIC
```

## Minimap Panels

Minimaps typically render a top-down or simplified view of the game world. In PyForge, you create a `Minimap` widget backed by a secondary camera:

```python
from pyforge.ui import Minimap, Anchor

minimap = Minimap(
    width=180,
    height=180,
    world_bounds=level.bounds,       # the area the minimap covers
    icon_set="default_minimap_icons", # registered icon atlas
    show_player_cone=True,
    cone_angle=60,
    background_color=Color(0.0, 0.0, 0.05, 0.8),
    border_color=Color(0.4, 0.4, 0.5),
    border_width=2,
    corner_radius=90,                # circular minimap
)

hud.add(minimap, anchor=Anchor.BOTTOM_RIGHT, offset=(-16, -16))
```

### Adding Minimap Icons

You can register custom icons for different entity types:

```python
minimap.register_icon("enemy", sprite="minimap_dot_red", scale=0.5)
minimap.register_icon("chest", sprite="minimap_chest", scale=0.6)
minimap.register_icon("quest", sprite="minimap_exclamation", scale=0.7)
```

Entities with a `minimap_icon` component are automatically picked up. You can also add or remove icons manually:

```python
marker_id = minimap.add_marker(world_pos=Vec2(340, 780), icon="quest")
minimap.remove_marker(marker_id)
```

## Handling Resolution Changes

The HUD automatically repositions anchored elements when the window is resized. If you need to run additional logic (for example, rescaling art), listen for the resize event:

```python
def on_resolution_changed(new_size):
    if new_size.x < 1280:
        minimap.set_size(120, 120)
    else:
        minimap.set_size(180, 180)

hud.on_resolution_changed.connect(on_resolution_changed)
```

## Layering Multiple HUD Groups

For complex interfaces (RPGs, strategy games), organise your HUD into named groups so you can show or hide entire sections at once:

```python
hud.create_group("combat", visible=True)
hud.create_group("dialogue", visible=False)

hud.add(health_bar, group="combat", anchor=Anchor.TOP_LEFT, offset=(16, 16))
hud.add(dialogue_box, group="dialogue", anchor=Anchor.BOTTOM_CENTER, offset=(0, -40))

# When dialogue starts
hud.set_group_visible("combat", False)
hud.set_group_visible("dialogue", True)
```

Groups do not affect z-ordering; they are purely an organisational and visibility tool.

## Tips and Best Practices

- Keep HUD draw calls minimal. Combine static elements into a single texture atlas where possible.
- Avoid per-frame string formatting in labels. Update score and timer text only when the underlying value changes.
- Test your HUD at multiple resolutions early. Anchor-based layout handles most cases, but custom art may need resolution-specific variants.
- Use `hud.set_input_passthrough(True)` on decorative elements so that clicks fall through to the game world beneath them.
