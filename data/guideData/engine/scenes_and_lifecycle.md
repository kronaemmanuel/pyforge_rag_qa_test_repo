# Understanding Scene Lifecycle in PyForge

Scenes are the fundamental building blocks of any PyForge application. A scene represents a distinct state of your game -- the title screen, a gameplay level, an inventory menu, or a cutscene. PyForge manages scenes through a structured lifecycle that gives you precise control over initialization, updates, and teardown.

## Creating a Scene

To create a scene, subclass `pyforge.Scene` and override the lifecycle hooks you need.

```python
from pyforge import Scene, GameObjectGroup

class BattleScene(Scene):
    def on_init(self):
        self.enemies = GameObjectGroup()
        self.score = 0

    def on_start(self):
        self.spawn_wave(wave_number=1)

    def on_update(self, dt):
        self.enemies.update(dt)
        self.check_collisions()

    def on_stop(self):
        self.save_score(self.score)
```

The `on_init` hook is called once when the scene is first constructed. Use it to declare instance variables and allocate resources that persist for the entire lifetime of the scene.

## Lifecycle Hooks in Detail

PyForge scenes progress through a well-defined sequence of hooks:

| Hook | When it fires | Typical use |
|------|--------------|-------------|
| `on_init` | Scene is instantiated | Declare variables, load assets |
| `on_start` | Scene becomes the active scene | Spawn objects, start music |
| `on_update(dt)` | Every frame while active | Game logic, movement |
| `on_late_update(dt)` | After all `on_update` calls | Camera follow, UI refresh |
| `on_pause` | Scene is paused but not removed | Pause music, show overlay |
| `on_resume` | Scene is unpaused | Resume music, hide overlay |
| `on_stop` | Scene is deactivated | Save state, release resources |

Hooks are always called in the order listed above. `on_update` and `on_late_update` are called every frame; the others are one-shot events triggered by scene transitions.

## Adding Game Objects to a Scene

Game objects must be registered with a scene to receive updates and be rendered.

```python
class ForestScene(Scene):
    def on_start(self):
        player = Player(x=100, y=200)
        self.add(player)

        for i in range(10):
            tree = Tree(x=i * 64, y=300)
            self.add(tree)
```

The `self.add()` method places the object into the scene's update and render lists. You can remove objects later with `self.remove(obj)`. Objects added to a scene automatically have their `scene` attribute set, so they can reference sibling objects through `self.scene`.

### Layered Rendering

By default, objects render in the order they were added. You can control draw order by specifying a layer:

```python
self.add(background, layer=0)
self.add(player, layer=5)
self.add(hud_overlay, layer=10)
```

Higher layer numbers are drawn on top of lower ones.

## Scene Transitions

PyForge provides a `Director` that manages the scene stack. Use it to switch between scenes.

```python
from pyforge import Director

# Replace the current scene entirely
Director.switch(BattleScene())

# Push a scene on top (the previous scene stays paused underneath)
Director.push(PauseMenuScene())

# Pop the top scene, resuming whatever was beneath it
Director.pop()
```

When you call `Director.switch(new_scene)`, the current scene receives `on_stop`, then the new scene receives `on_init` (if it has not been initialized yet) followed by `on_start`. When you `push`, the current scene receives `on_pause` instead of `on_stop`, so its state is preserved.

### Animated Transitions

You can supply a transition effect when switching scenes:

```python
from pyforge.transitions import FadeTransition

Director.switch(BattleScene(), transition=FadeTransition(duration=0.5))
```

Built-in transitions include `FadeTransition`, `SlideTransition`, and `WipeTransition`. You can create custom transitions by subclassing `pyforge.transitions.Transition`.

## Practical Tips

- Keep `on_update` lightweight. Heavy computation should be deferred or spread across frames using coroutines via `self.start_coroutine()`.
- Use `on_pause` / `on_resume` to manage audio so that music does not continue playing when a menu is layered on top.
- Avoid circular references between scenes. Pass data through the `Director.switch(scene, context={...})` mechanism instead of storing references to other scene instances.
