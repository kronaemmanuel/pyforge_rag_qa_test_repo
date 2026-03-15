# Setting Up PhysicsWorld

The `PhysicsWorld` is the core simulation container in PyForge's physics system. It manages all rigid bodies, constraints, and collision detection within your scene. Before any physics-driven behavior can occur, you need to create and configure a `PhysicsWorld` instance.

## Creating a PhysicsWorld

To get started, instantiate a `PhysicsWorld` and attach it to your active scene through the `PhysicsPlugin`:

```python
from pyforge.physics import PhysicsWorld, PhysicsPlugin

world = PhysicsWorld()
scene.register_plugin(PhysicsPlugin(world))
```

The `PhysicsPlugin` hooks into the scene's update loop and ensures the physics simulation advances each frame. You can only attach one `PhysicsPlugin` per scene; attempting to register a second will raise a `DuplicatePluginError`.

## Configuring Gravity

By default, `PhysicsWorld` applies a downward gravitational acceleration of `(0, -9.81)` meters per second squared. You can customize gravity at creation time or change it later:

```python
# Set gravity at construction
world = PhysicsWorld(gravity=(0, -20.0))

# Modify gravity at runtime
world.gravity = (0, 0)  # zero-gravity environment
```

Gravity is specified as a two-component tuple `(x, y)`. Setting a positive `y` value simulates an upward pull, which can be useful for underwater or space-themed levels.

## The Step Function

The physics simulation advances through discrete time steps. The `PhysicsPlugin` calls `world.step(delta_time)` automatically each frame, but you can also invoke it manually for custom update schemes:

```python
# Manual stepping with a fixed timestep
fixed_dt = 1.0 / 60.0
world.step(fixed_dt)
```

For deterministic results, PyForge recommends using a fixed timestep rather than relying on variable frame deltas. You can configure the plugin to use fixed stepping:

```python
plugin = PhysicsPlugin(world, fixed_step=True, step_rate=60)
scene.register_plugin(plugin)
```

When `fixed_step` is enabled, the plugin accumulates elapsed time and performs as many fixed-size steps as needed each frame, with leftover time carried forward. This prevents physics instability on machines with fluctuating frame rates.

## Time Scale

You can slow down or speed up the simulation without changing the step rate by adjusting the `time_scale` property:

```python
world.time_scale = 0.5   # half-speed (slow motion)
world.time_scale = 2.0   # double-speed
world.time_scale = 1.0   # normal speed (default)
```

The time scale is a multiplier applied to `delta_time` before each step. Values between `0.0` and `1.0` produce slow-motion effects, while values above `1.0` accelerate the simulation. Setting `time_scale` to `0.0` effectively freezes physics without fully pausing the world.

## Pausing the Simulation

To pause and resume the physics simulation entirely, use the `paused` flag:

```python
world.paused = True   # freeze all physics activity
world.paused = False  # resume simulation
```

While paused, calls to `world.step()` return immediately without advancing the simulation. This differs from setting `time_scale = 0.0` in that pausing also suppresses collision event callbacks, whereas a zero time scale still processes overlapping colliders and fires trigger events.

You can check the current state at any time:

```python
if not world.paused:
    print("Simulation is running")
```

## Cleaning Up

When transitioning between scenes, the `PhysicsPlugin` automatically calls `world.clear()` during scene teardown. If you need to reset the world manually, you can call:

```python
world.clear()  # removes all bodies, joints, and pending events
```

This destroys every physics object but keeps the world instance and its configuration intact, so you can repopulate it without recreating the plugin.
