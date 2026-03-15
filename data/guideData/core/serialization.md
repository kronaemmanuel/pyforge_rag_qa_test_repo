# Serialization

Saving and loading game state is a fundamental requirement for most games. PyForge provides the `Serializable` mixin that makes it straightforward to convert your objects into JSON and restore them later. This guide covers basic usage, custom fields, nested objects, and versioning.

## The Serializable Mixin

Any class that inherits from `Serializable` gains two key methods:

- `to_dict()` -- returns a plain Python dictionary representing the object's state.
- `from_dict(data)` -- a class method that reconstructs an instance from a dictionary.

```python
from pyforge.serialization import Serializable

class PlayerState(Serializable):
    def __init__(self, name: str, health: int, x: float, y: float):
        self.name = name
        self.health = health
        self.x = x
        self.y = y
```

By default, `to_dict` serializes every instance attribute that does not start with an underscore.

## Converting Game State to JSON

Once your class uses the mixin, serialization is a single call:

```python
import json

player = PlayerState("Kael", health=100, x=320.0, y=480.0)
data = player.to_dict()

json_string = json.dumps(data, indent=2)
print(json_string)
```

Output:

```json
{
  "__type__": "PlayerState",
  "name": "Kael",
  "health": 100,
  "x": 320.0,
  "y": 480.0
}
```

The `__type__` key is injected automatically so the loader knows which class to instantiate during deserialization.

## Loading Saved Games

To restore an object, pass the dictionary to `from_dict`:

```python
with open("savegame.json", "r") as f:
    raw = json.load(f)

player = PlayerState.from_dict(raw)
print(player.name)   # "Kael"
print(player.health)  # 100
```

For convenience, PyForge also offers a registry-based loader that resolves the class from `__type__` automatically:

```python
from pyforge.serialization import load_object

obj = load_object(raw)  # returns a PlayerState instance
```

This is especially helpful when your save file contains a heterogeneous list of objects.

## Custom Serialization Fields

Sometimes you want to exclude certain attributes or rename fields in the output. Use the `serialize_fields` class variable to control this:

```python
class Inventory(Serializable):
    serialize_fields = ["items", "gold"]

    def __init__(self):
        self.items = []
        self.gold = 0
        self._cache = {}  # excluded because of underscore
        self.ui_ref = None  # excluded because not in serialize_fields
```

When `serialize_fields` is defined, only the listed attributes appear in the output dictionary.

### Field Aliases

You can rename a field in the serialized output using a tuple:

```python
class Inventory(Serializable):
    serialize_fields = [
        "items",
        ("gold", "gold_coins"),  # stored as "gold_coins" in JSON
    ]
```

This is useful when your save format needs to match an external schema or when you have refactored attribute names and want backward-compatible files.

## Nested Serializable Objects

If an attribute is itself `Serializable`, `to_dict` recurses into it automatically:

```python
class GameSave(Serializable):
    def __init__(self, player: PlayerState, level: int):
        self.player = player
        self.level = level

save = GameSave(player=PlayerState("Kael", 100, 320.0, 480.0), level=5)
data = save.to_dict()
```

The resulting dictionary will contain a nested dictionary for `player`, including its own `__type__` tag. The `from_dict` loader reconstructs the full object tree.

### Collections of Serializable Objects

Lists and dictionaries containing `Serializable` instances are handled transparently:

```python
class Party(Serializable):
    def __init__(self):
        self.members = []  # list of PlayerState objects

    def add_member(self, member: PlayerState):
        self.members.append(member)
```

Each element in `members` will be individually serialized and tagged.

## Versioning Strategies

As your game evolves, the shape of your saved data will change. PyForge supports a lightweight versioning mechanism through the `schema_version` class variable:

```python
class PlayerState(Serializable):
    schema_version = 2

    def __init__(self, name, health, x, y, mana=50):
        self.name = name
        self.health = health
        self.x = x
        self.y = y
        self.mana = mana  # added in version 2

    @classmethod
    def migrate(cls, data: dict, from_version: int) -> dict:
        if from_version < 2:
            data["mana"] = 50  # assign default for old saves
        return data
```

When `from_dict` encounters a `__version__` key in the data that is lower than the current `schema_version`, it calls `migrate` before constructing the object. This lets you add, remove, or transform fields without breaking existing save files.

### Migration Best Practices

- Always increment `schema_version` when you change the set of serialized fields.
- Write migrations as sequential steps so that a version-1 save can upgrade through version 2, then 3, and so on.
- Include unit tests for each migration path to catch regressions early.
- Keep a migration log in your project notes so the team knows which version introduced which fields.

## File Format Recommendations

While JSON is the default, you can plug in any encoder that converts dictionaries to bytes. PyForge includes optional adapters for MessagePack and CBOR for smaller file sizes:

```python
from pyforge.serialization import save_to_file, load_from_file

save_to_file(game_save, "save_slot_1.pfg", format="msgpack")
loaded = load_from_file("save_slot_1.pfg")
```

The `.pfg` extension is a convention, not a requirement. The format is detected from the header bytes during loading.
