# Working with RigidBody

A `RigidBody` represents a physical object that participates in PyForge's physics simulation. Rigid bodies can be pushed by forces, bounce off surfaces, and interact with other bodies through collisions and joints.

## Body Types

PyForge supports three rigid body types, each suited to different gameplay roles:

- **Dynamic** -- Fully simulated bodies that respond to forces, gravity, and collisions. Use these for player characters, projectiles, crates, and anything that moves under physics control.
- **Static** -- Immovable bodies that never respond to forces or collisions. Ideal for floors, walls, and fixed platforms. Static bodies still participate in collision detection so that dynamic bodies can bounce off them.
- **Kinematic** -- Bodies that move only when you set their velocity directly. They are unaffected by forces and gravity but can push dynamic bodies out of the way. Use kinematic bodies for moving platforms, elevators, and scripted obstacles.

## Creating a RigidBody

```python
from pyforge.physics import RigidBody, BodyType

# Dynamic body (default)
player_body = RigidBody(body_type=BodyType.DYNAMIC)

# Static body
floor_body = RigidBody(body_type=BodyType.STATIC)

# Kinematic body
platform_body = RigidBody(body_type=BodyType.KINEMATIC)
```

## Attaching to Game Objects

A `RigidBody` on its own does nothing visible. You attach it to a `GameObject` so the physics simulation drives the object's transform:

```python
from pyforge.core import GameObject

crate = GameObject("Crate")
crate.add_component(RigidBody(body_type=BodyType.DYNAMIC))
```

Once attached, the `RigidBody` synchronizes position and rotation from the physics world back to the game object every frame. If you manually set the game object's position while a dynamic body is attached, the body will snap to the new location at the start of the next physics step.

## Mass, Friction, and Restitution

Every `RigidBody` exposes material properties that control how it behaves during collisions:

```python
body = crate.get_component(RigidBody)

body.mass = 5.0          # kilograms
body.friction = 0.4      # coefficient of friction (0 = ice, 1 = rubber)
body.restitution = 0.3   # bounciness (0 = no bounce, 1 = perfectly elastic)
```

- **mass** determines how much force is needed to accelerate the body. Heavier objects are harder to push and exert more force on objects they collide with.
- **friction** controls how quickly a sliding body decelerates when in contact with another surface. The effective friction between two contacting bodies is the geometric mean of their individual friction values.
- **restitution** controls the elasticity of collisions. A value of `1.0` means the body bounces back with no energy loss, while `0.0` means it stops dead on impact.

Setting `mass` to `0` on a dynamic body is not allowed and will raise a `ValueError`. If you need an immovable object, use `BodyType.STATIC` instead.

## Applying Forces and Impulses

Forces and impulses are the primary ways to make dynamic bodies move:

```python
body = player.get_component(RigidBody)

# Apply a continuous force (acceleration over time)
body.apply_force((500.0, 0.0))

# Apply a one-time impulse (instant velocity change)
body.apply_impulse((0.0, 300.0))

# Apply force at a specific world point (causes torque)
body.apply_force_at_point((100.0, 0.0), point=(2.0, 1.0))
```

**Forces** are accumulated each frame and integrated during `world.step()`. They produce smooth, gradual acceleration and should be applied every frame for continuous effects like thrust or wind.

**Impulses** apply an instantaneous change in velocity. They are useful for one-off events such as jumps, explosions, or hit reactions. Because impulses bypass accumulation, calling `apply_impulse` once is sufficient.

Both methods accept a two-component tuple representing the direction and magnitude of the force or impulse vector in world-space units.

## Velocity and Angular Velocity

You can read or directly set a body's linear and angular velocity:

```python
print(body.velocity)           # (vx, vy) tuple
body.velocity = (0.0, 0.0)     # stop the body instantly

print(body.angular_velocity)   # radians per second
body.angular_velocity = 3.14   # spin the body
```

Directly setting velocity is handy for kinematic bodies or for clamping maximum speed on a player character.

## Sleep Behavior

To save processing power, PyForge puts bodies to **sleep** when they come to rest. A sleeping body skips simulation until something wakes it -- for example, another body colliding with it or a force being applied.

```python
# Check if a body is sleeping
if body.is_sleeping:
    print("Body is at rest")

# Manually wake a body
body.wake_up()

# Prevent a body from ever sleeping
body.can_sleep = False
```

By default, a dynamic body goes to sleep after remaining nearly motionless for `0.5` seconds. You can adjust this threshold:

```python
body.sleep_threshold = 1.0   # seconds of inactivity before sleep
```

Setting `can_sleep = False` is useful for bodies that must always respond to collision events, such as a player character standing on a moving platform. However, disabling sleep globally across many bodies will negatively impact performance, so use it sparingly.

## Locking Axes

Sometimes you need to restrict a body's movement to specific axes. For example, a side-scrolling character should not rotate:

```python
body.lock_rotation = True       # prevent rotation entirely
body.lock_position_x = True     # prevent horizontal movement
body.lock_position_y = True     # prevent vertical movement
```

Axis locks apply after all forces and impulses have been resolved, so locked axes will always read as zero velocity in the constrained direction.
