# PyForge Package Taxonomy and Class Inventory

This document defines the fictional PyForge framework's package structure, class hierarchy, and relationships used to populate the graph database.

## Packages

### `core` — Foundation layer
Base abstractions shared across the framework.

| Class            | Description                                      |
|------------------|--------------------------------------------------|
| `Base`           | Root class for all PyForge objects                |
| `EventEmitter`   | Mixin for publish/subscribe event handling        |
| `Serializable`   | Mixin for JSON serialization/deserialization      |
| `Vector2`        | 2D vector math utility                           |
| `ResourceManager`| Centralized asset loading and caching            |

### `engine` — Game object layer
Scene graph, rendering primitives, and game loop.

| Class             | Description                                          |
|-------------------|------------------------------------------------------|
| `GameObject`      | Base entity in the scene graph                       |
| `Sprite`          | Renders a static image at a position                 |
| `AnimatedSprite`  | Sprite with frame-based animation support            |
| `Scene`           | Container for game objects with lifecycle hooks       |
| `Camera`          | Viewport control with pan, zoom, and follow           |
| `TileMap`         | Grid-based tile rendering from a tileset             |
| `ParticleEmitter` | Spawns and manages particle effects                  |
| `TransformPlugin` | Plugin that adds transform hierarchy to GameObjects  |

### `physics` — Physics simulation
2D rigid body dynamics and collision detection.

| Class            | Description                                       |
|------------------|---------------------------------------------------|
| `PhysicsWorld`   | Simulation container with gravity and step control|
| `RigidBody`      | Movable body with mass, velocity, and forces      |
| `Collider`       | Abstract base for collision shapes                |
| `BoxCollider`    | Axis-aligned rectangular collision shape           |
| `CircleCollider` | Circular collision shape                          |
| `PhysicsPlugin`  | Plugin that attaches physics to a Scene           |

### `ui` — User interface widgets
HUD and menu elements rendered above the game scene.

| Class       | Description                                    |
|-------------|------------------------------------------------|
| `Widget`    | Base class for all UI elements                 |
| `Button`    | Clickable widget with label and callback       |
| `Panel`     | Rectangular container that groups child widgets|
| `Label`     | Text display widget                            |
| `TextInput` | Editable single-line text field                |
| `HUD`       | Overlay manager anchored to screen coordinates |

### `audio` — Sound system
Playback, mixing, and spatial audio.

| Class          | Description                                     |
|----------------|--------------------------------------------------|
| `AudioManager` | Singleton that owns the audio context            |
| `Sound`        | One-shot sound effect with volume and pitch      |
| `Music`        | Looping background music with crossfade support  |
| `SpatialAudio` | Positional audio tied to a GameObject            |

## Total: 29 classes across 5 packages

## Inheritance Relationships

```
Base
 ├── EventEmitter (mixin)
 ├── Serializable (mixin)
 ├── Vector2
 ├── ResourceManager
 ├── GameObject
 │    ├── Sprite
 │    │    └── AnimatedSprite
 │    ├── TileMap
 │    └── ParticleEmitter
 ├── Scene
 ├── Camera
 ├── PhysicsWorld
 ├── RigidBody
 ├── Collider
 │    ├── BoxCollider
 │    └── CircleCollider
 ├── Widget
 │    ├── Button
 │    ├── Panel
 │    ├── Label
 │    ├── TextInput
 │    └── HUD
 ├── AudioManager
 ├── Sound
 ├── Music
 └── SpatialAudio
```

## Mixin / Plugin Relationships

- `EventEmitter` is mixed into: `GameObject`, `Scene`, `Widget`, `AudioManager`
- `Serializable` is mixed into: `GameObject`, `Scene`, `TileMap`
- `TransformPlugin` plugs into: `Scene`
- `PhysicsPlugin` plugs into: `Scene`

## Guide Topics

| Package  | Guide Topics                                              |
|----------|-----------------------------------------------------------|
| core     | Getting started, event system, serialization, vectors     |
| engine   | Scenes and lifecycle, sprites, animation, tilemaps, particles, camera |
| physics  | Physics world setup, rigid bodies, collision detection    |
| ui       | Widget basics, building HUDs, forms and input             |
| audio    | Playing sounds, background music, spatial audio, mobile caveats |

## Forum Topic Categories

- Bug reports (e.g., "collision not detected", "sprite flickers")
- How-to questions (e.g., "how to add parallax scrolling", "how to play spatial audio")
- Feature discussions (e.g., "request: joystick widget", "tilemap rotation support")
- Performance questions (e.g., "particle emitter lag", "too many rigid bodies")
- Integration questions (e.g., "using physics with tilemaps", "HUD over scene")
