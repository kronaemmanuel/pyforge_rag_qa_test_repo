# Event System

PyForge includes a built-in publish-subscribe messaging layer powered by the `EventEmitter` class. This system lets different parts of your game communicate without tight coupling -- a scene can broadcast that the player scored a point, and any number of listeners can react independently.

## Overview

The event system follows a straightforward pattern:

1. A producer **emits** a named event, optionally attaching data.
2. One or more consumers **listen** for that event and execute callback functions when it fires.

Every `Base` instance exposes an `EventEmitter` at `self.events`, but you can also create standalone emitters for subsystem-specific messaging.

## Registering Listeners

Use the `on` method to attach a callback to a named event:

```python
from pyforge import Base

class BattleScene(Base):
    def on_ready(self):
        self.events.on("enemy_defeated", self.handle_enemy_defeated)
        self.events.on("enemy_defeated", self.update_score)

    def handle_enemy_defeated(self, enemy_data):
        print(f"Enemy '{enemy_data['name']}' was defeated!")

    def update_score(self, enemy_data):
        self.score += enemy_data.get("points", 10)
```

Multiple listeners can subscribe to the same event. They will all be invoked when the event fires.

### One-Time Listeners

If a callback should only execute once, use `once` instead of `on`:

```python
self.events.once("game_over", self.show_final_screen)
```

After the first `game_over` event, the listener is automatically removed.

## Emitting Events

Trigger an event with `emit`, passing the event name and any data payload:

```python
def on_update(self, dt):
    if self.current_enemy.health <= 0:
        self.events.emit("enemy_defeated", {
            "name": self.current_enemy.name,
            "points": self.current_enemy.reward,
            "position": self.current_enemy.position,
        })
```

The data argument can be any Python object -- a dictionary, a dataclass instance, or even `None` if no payload is needed.

## Removing Handlers

To unsubscribe a specific callback, call `off`:

```python
self.events.off("enemy_defeated", self.handle_enemy_defeated)
```

If you need to remove every listener for a given event:

```python
self.events.off_all("enemy_defeated")
```

To clear every listener on the emitter entirely:

```python
self.events.clear()
```

This is useful during scene transitions where you want a clean slate.

## Custom Event Names

Event names are plain strings. PyForge does not enforce a naming convention, but the recommended practice is to use `snake_case` with a descriptive prefix:

```python
# Recommended naming patterns
"player_health_changed"
"inventory_item_added"
"ui_dialog_opened"
"network_message_received"
```

You can also namespace events using dot notation for larger projects:

```python
"combat.attack_landed"
"combat.round_started"
"audio.track_finished"
```

There is no limit on the number of distinct event names.

## Event Ordering and Priority

By default, listeners fire in the order they were registered. If you need finer control, pass a `priority` parameter when subscribing:

```python
self.events.on("player_damaged", self.apply_armor, priority=10)
self.events.on("player_damaged", self.flash_screen, priority=5)
self.events.on("player_damaged", self.log_damage, priority=1)
```

Higher priority values execute first. When two listeners share the same priority, registration order is used as a tiebreaker.

### Stopping Propagation

A listener can prevent subsequent listeners from running by returning `EventEmitter.STOP`:

```python
from pyforge.events import EventEmitter

def apply_shield(self, damage_data):
    if self.shield_active:
        damage_data["amount"] = 0
        return EventEmitter.STOP  # no further handlers will run
```

This is particularly useful for input handling where you want a focused UI element to consume a click before it reaches the game world beneath it.

## Standalone Emitters

You do not have to rely on the emitter attached to `Base`. Creating a dedicated emitter for a subsystem keeps concerns separated:

```python
from pyforge.events import EventEmitter

class AudioManager:
    def __init__(self):
        self.bus = EventEmitter()

    def play_track(self, track_name):
        # ... playback logic ...
        self.bus.emit("track_started", {"track": track_name})
```

Other systems can subscribe to `audio_manager.bus` without knowing anything else about `AudioManager`.

## Debugging Events

Enable event tracing for development builds by setting the `trace` flag:

```python
self.events.trace = True
```

When tracing is active, every `emit` call logs the event name, payload summary, and the number of listeners invoked to the PyForge debug console.
