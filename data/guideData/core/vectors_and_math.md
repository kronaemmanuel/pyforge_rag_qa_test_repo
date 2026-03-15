# Vectors and Math

The `Vector2` class is PyForge's workhorse for all 2D spatial calculations. Whether you are positioning sprites, computing projectile trajectories, or checking line-of-sight, `Vector2` provides a clean and efficient API.

## Creating Vectors

Import the class from `pyforge.math` and construct instances with x and y components:

```python
from pyforge.math import Vector2

position = Vector2(100, 250)
velocity = Vector2(3.5, -1.2)
origin = Vector2.zero()   # shorthand for Vector2(0, 0)
one = Vector2.one()       # shorthand for Vector2(1, 1)
```

Vectors are immutable by default. Operations return new `Vector2` instances rather than modifying the original, which prevents accidental side effects in your game logic.

## Basic Arithmetic

Standard operators are overloaded for intuitive math:

```python
a = Vector2(10, 20)
b = Vector2(3, 7)

c = a + b        # Vector2(13, 27)
d = a - b        # Vector2(7, 13)
e = a * 2        # Vector2(20, 40)  -- scalar multiplication
f = a / 4        # Vector2(2.5, 5.0)
g = -a           # Vector2(-10, -20)
```

Component-wise multiplication is available through the `scale` method:

```python
result = a.scale(b)  # Vector2(30, 140)
```

## Magnitude and Normalization

The **magnitude** (length) of a vector tells you how far it reaches from the origin:

```python
v = Vector2(3, 4)
print(v.magnitude)      # 5.0
print(v.sqr_magnitude)  # 25  -- avoids the square-root, useful for comparisons
```

**Normalization** produces a unit vector (magnitude of 1) pointing in the same direction:

```python
direction = v.normalized()
print(direction)           # Vector2(0.6, 0.8)
print(direction.magnitude) # 1.0
```

A common pattern is to normalize a direction vector and then multiply by a desired speed:

```python
target = Vector2(400, 300)
current = Vector2(100, 100)
direction = (target - current).normalized()
move = direction * speed * dt
```

## Dot Product

The **dot product** measures how aligned two vectors are. It returns a scalar:

```python
a = Vector2(1, 0)
b = Vector2(0, 1)
c = Vector2(1, 0)

print(a.dot(b))  # 0.0   -- perpendicular
print(a.dot(c))  # 1.0   -- perfectly aligned
print(a.dot(-c)) # -1.0  -- opposite directions
```

### Practical Uses

- **Field-of-view checks**: if `forward.dot(to_target.normalized()) > 0.5`, the target is roughly within a 120-degree cone.
- **Surface reflection**: compute the reflected direction of a projectile bouncing off a wall using the surface normal and the dot product.
- **Slope detection**: determine whether a character is standing on flat ground or a steep incline.

## Distance Calculations

Calculate the distance between two points with the `distance_to` method:

```python
player_pos = Vector2(200, 150)
enemy_pos = Vector2(500, 400)

dist = player_pos.distance_to(enemy_pos)
print(dist)  # 390.51...
```

For performance-critical code where you only need to compare distances (not use their exact value), use the squared variant:

```python
if player_pos.sqr_distance_to(enemy_pos) < detection_range ** 2:
    enemy.alert()
```

This avoids the cost of a square-root calculation, which matters when you are checking hundreds of entities every frame.

## Linear Interpolation

**Lerp** (linear interpolation) smoothly blends between two vectors. The `t` parameter ranges from 0 (returns `a`) to 1 (returns `b`):

```python
start = Vector2(0, 0)
end = Vector2(100, 50)

mid = Vector2.lerp(start, end, 0.5)   # Vector2(50, 25)
quarter = Vector2.lerp(start, end, 0.25)  # Vector2(25, 12.5)
```

### Smooth Movement

Lerp is ideal for camera follow systems and easing animations:

```python
def on_update(self, dt):
    target = self.player.position
    self.camera.position = Vector2.lerp(
        self.camera.position,
        target,
        1 - (0.01 ** dt)  # smooth exponential decay
    )
```

The expression `1 - (0.01 ** dt)` creates frame-rate-independent smoothing, so the camera moves identically whether the game runs at 30 or 144 frames per second.

## Rotation

Rotate a vector by an angle in radians using the `rotated` method:

```python
import math

forward = Vector2(1, 0)
turned = forward.rotated(math.pi / 4)  # 45 degrees counter-clockwise
print(turned)  # approximately Vector2(0.707, 0.707)
```

To get the angle a vector makes with the positive x-axis:

```python
v = Vector2(1, 1)
angle = v.angle()  # returns math.pi / 4 (0.785... radians)
```

### Calculating the Angle Between Two Vectors

```python
a = Vector2(1, 0)
b = Vector2(0, 1)

angle_between = a.angle_to(b)  # math.pi / 2 (90 degrees)
```

This is a signed angle, so it returns negative values for clockwise rotation and positive for counter-clockwise. Use `abs()` if you only care about the magnitude of the turn.

## Utility Methods

`Vector2` includes several additional helpers:

| Method | Description |
|---|---|
| `reflect(normal)` | Reflects the vector across a surface normal |
| `project(onto)` | Projects the vector onto another vector |
| `perpendicular()` | Returns a vector rotated 90 degrees |
| `clamped(max_length)` | Returns a vector with magnitude capped at `max_length` |
| `move_toward(target, max_delta)` | Moves toward `target` by at most `max_delta` units |
| `abs()` | Returns a vector with absolute values for each component |

## Performance Tips

- Prefer `sqr_magnitude` and `sqr_distance_to` over their non-squared counterparts when you only need to compare magnitudes.
- Cache normalized directions if the source vector does not change every frame.
- Use `Vector2.zero()` instead of `Vector2(0, 0)` to take advantage of the cached singleton instance.
- For bulk operations on thousands of vectors, consider using PyForge's `VectorBatch` class which processes arrays through optimized native code.
