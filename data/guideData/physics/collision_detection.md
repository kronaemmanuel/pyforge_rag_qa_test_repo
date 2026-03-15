# Collision Detection with Collider Shapes

Colliders define the geometric shape that PyForge's physics engine uses to detect overlaps and contacts between objects. A `RigidBody` alone has no shape; you must attach one or more `Collider` components to give it a physical presence in the world.

## Collider Types

PyForge provides several built-in collider shapes. Choose the simplest shape that reasonably approximates your game object's visual outline, since simpler shapes are cheaper to evaluate.

### BoxCollider

A rectangular collider defined by width and height, centered on the game object's origin:

```python
from pyforge.physics import BoxCollider

box = BoxCollider(width=2.0, height=1.0)
crate.add_component(box)
```

You can apply an offset to shift the collider relative to the object's transform:

```python
box = BoxCollider(width=2.0, height=1.0, offset=(0.5, 0.0))
```

`BoxCollider` is the most commonly used shape. It works well for tiles, platforms, crates, doors, and UI hit regions.

### CircleCollider

A circular collider defined by a radius:

```python
from pyforge.physics import CircleCollider

circle = CircleCollider(radius=0.5)
ball.add_component(circle)
```

Circle-vs-circle and circle-vs-box checks are extremely fast, making `CircleCollider` a great choice for projectiles, coins, particles, and round characters. Like `BoxCollider`, it supports an `offset` parameter.

### PolygonCollider

For irregular shapes, you can define a convex polygon with up to 8 vertices:

```python
from pyforge.physics import PolygonCollider

vertices = [(0, 0), (1, 0), (1.5, 0.8), (0.75, 1.2), (-0.5, 0.8)]
poly = PolygonCollider(vertices=vertices)
rock.add_component(poly)
```

Vertices must be specified in counter-clockwise order and must form a convex hull. If you supply concave vertices, PyForge will automatically compute the convex hull and log a warning.

## Triggers vs Solid Colliders

Every collider can operate in one of two modes:

- **Solid** (default) -- The collider generates contact forces and prevents objects from passing through each other.
- **Trigger** -- The collider detects overlaps but does not generate any physical response. Objects pass through triggers freely.

```python
# Create a trigger zone
zone = BoxCollider(width=5.0, height=5.0)
zone.is_trigger = True
checkpoint.add_component(zone)
```

Triggers are ideal for detecting when a player enters a region, picking up items, activating cutscenes, or defining damage zones.

## Collision Layers and Masks

Collision layers let you control which objects can interact with each other. Each collider is assigned to one or more **layers** and has a **mask** that specifies which layers it can collide with.

```python
# Define named layers
LAYER_PLAYER = 1
LAYER_ENEMY = 2
LAYER_PROJECTILE = 4
LAYER_ENVIRONMENT = 8

# Player collides with enemies and environment
player_collider = BoxCollider(width=1.0, height=2.0)
player_collider.layer = LAYER_PLAYER
player_collider.mask = LAYER_ENEMY | LAYER_ENVIRONMENT

# Enemy projectiles collide only with the player
bullet_collider = CircleCollider(radius=0.1)
bullet_collider.layer = LAYER_PROJECTILE
bullet_collider.mask = LAYER_PLAYER
```

A collision or trigger event fires only when both colliders agree: collider A's mask must include collider B's layer **and** collider B's mask must include collider A's layer. This two-way requirement prevents asymmetric surprises.

By default, all colliders are assigned to layer `1` with a mask of `0xFFFF` (collide with everything).

## Handling Collision Events

When two solid colliders make contact, PyForge dispatches events to both game objects. You handle these events by implementing callback methods on a component:

```python
from pyforge.core import Component

class PlayerController(Component):
    def on_collision_enter(self, other, contact):
        """Called once when contact begins."""
        print(f"Hit {other.game_object.name}")
        print(f"Contact point: {contact.point}")
        print(f"Contact normal: {contact.normal}")
        print(f"Impact force: {contact.impulse}")

    def on_collision_exit(self, other, contact):
        """Called once when contact ends."""
        print(f"Separated from {other.game_object.name}")
```

For trigger colliders, the equivalent callbacks are `on_trigger_enter` and `on_trigger_exit`:

```python
class Checkpoint(Component):
    def on_trigger_enter(self, other):
        """Called when another collider enters this trigger."""
        if other.game_object.tag == "Player":
            self.save_progress()

    def on_trigger_exit(self, other):
        """Called when another collider leaves this trigger."""
        pass
```

Note that trigger callbacks do not receive a `contact` parameter because no physical contact is generated.

## Overlap Detection

Sometimes you need to query collisions on demand rather than waiting for callbacks. The `PhysicsWorld` provides overlap query methods for this purpose:

```python
from pyforge.physics import PhysicsWorld

world = scene.get_plugin(PhysicsWorld)

# Find all colliders overlapping a point
hits = world.overlap_point((5.0, 3.0))

# Find all colliders overlapping a box region
hits = world.overlap_box(center=(10.0, 5.0), size=(4.0, 2.0))

# Find all colliders overlapping a circle region
hits = world.overlap_circle(center=(0.0, 0.0), radius=3.0)
```

Each method returns a list of `Collider` references. You can further filter results by layer:

```python
hits = world.overlap_circle(
    center=(0.0, 0.0),
    radius=3.0,
    mask=LAYER_ENEMY | LAYER_PROJECTILE
)

for collider in hits:
    print(collider.game_object.name)
```

Overlap queries are evaluated against the current state of the physics world and do not trigger any callbacks. They are useful for area-of-effect abilities, proximity checks, line-of-sight tests, and spawning safety checks.

## Raycasting

For directional queries, use raycasting to find the first collider along a line:

```python
hit = world.raycast(origin=(0.0, 1.0), direction=(1.0, 0.0), max_distance=50.0)

if hit:
    print(f"Hit {hit.collider.game_object.name} at {hit.point}")
    print(f"Distance: {hit.distance}")
    print(f"Surface normal: {hit.normal}")
```

You can also perform a ray cast that returns all intersections along the ray, sorted by distance:

```python
all_hits = world.raycast_all(
    origin=(0.0, 1.0),
    direction=(1.0, 0.0),
    max_distance=50.0,
    mask=LAYER_ENVIRONMENT
)

for hit in all_hits:
    print(f"{hit.collider.game_object.name} at distance {hit.distance}")
```

Raycasts respect collision masks, so you can target specific layers for queries like ground detection or line-of-sight checks.
