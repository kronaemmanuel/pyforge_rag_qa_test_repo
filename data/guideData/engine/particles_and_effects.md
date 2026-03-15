# Creating Visual Effects with ParticleEmitter

Particle systems bring life to a game -- sparks flying from a welding torch, smoke rising from a chimney, rain falling across a battlefield. PyForge provides the `ParticleEmitter` class, a flexible and performant particle system that covers the vast majority of 2D visual effect needs.

## Basic Setup

A `ParticleEmitter` is a `GameObject` that you add to a scene like anything else.

```python
from pyforge.particles import ParticleEmitter

class CampfireScene(Scene):
    def on_start(self):
        fire = ParticleEmitter(
            position=(400, 300),
            rate=30,               # Particles per second
            life=1.5,              # Each particle lives 1.5 seconds
            speed=(20, 60),        # Random speed between 20 and 60 px/s
            angle=(-100, -80),     # Emit upward with slight spread
        )
        self.add(fire)
```

Once added, the emitter begins spawning particles immediately. Each particle is a lightweight object with its own position, velocity, lifetime, color, and size -- but they are all managed internally by the emitter for maximum efficiency.

## Emission Modes

### Continuous Mode

The default mode. Particles are emitted steadily at the configured `rate` (particles per second) for as long as the emitter is active.

```python
emitter.rate = 50       # 50 particles per second
emitter.active = True   # Start emitting (default)
emitter.active = False  # Stop emitting; existing particles finish their life
```

### Burst Mode

Emit a fixed number of particles all at once, then stop. Useful for explosions, hit impacts, and collectible pickups.

```python
emitter.emit_burst(count=80)
```

You can combine burst and continuous modes on the same emitter. Calling `emit_burst` does not interfere with the continuous emission rate.

## Particle Properties

Every property can be set to a fixed value or a `(min, max)` tuple for per-particle randomisation.

| Property | Type | Description |
|----------|------|-------------|
| `life` | float or (float, float) | How long each particle lives in seconds |
| `speed` | float or (float, float) | Initial speed in pixels per second |
| `angle` | float or (float, float) | Emission angle in degrees (0 = right, 90 = down) |
| `spread` | float | Angular spread added to `angle` |
| `gravity` | (float, float) | Constant acceleration applied every frame |
| `start_color` | Color | Colour at birth |
| `end_color` | Color | Colour at death (linearly interpolated) |
| `start_size` | float or (float, float) | Scale at birth |
| `end_size` | float or (float, float) | Scale at death |
| `rotation_speed` | float or (float, float) | Degrees per second |
| `damping` | float | Velocity multiplier per second (0.9 = gradual slowdown) |

### Example: Explosion Effect

```python
explosion = ParticleEmitter(
    position=impact_point,
    life=(0.3, 0.8),
    speed=(100, 300),
    angle=(0, 360),
    start_color=Color(255, 200, 50),
    end_color=Color(180, 40, 0, 0),   # Fade to transparent red
    start_size=1.5,
    end_size=0.2,
    gravity=(0, 80),
    damping=0.92,
)
explosion.emit_burst(count=120)
```

## Particle Textures

By default, particles are rendered as small filled circles. You can assign a texture for richer visuals:

```python
emitter.texture = emitter.load_image("assets/particles/smoke_puff.png")
```

All particles from that emitter will use the same texture. If you need multiple textures in one effect, use multiple emitters grouped under a common parent `GameObject`.

### Texture Atlases

For particle variety without extra draw calls, use a texture atlas:

```python
from pyforge.particles import ParticleAtlas

atlas = ParticleAtlas("assets/particles/sparks_atlas.png", frame_size=(8, 8))
emitter.texture_atlas = atlas
emitter.texture_pick_mode = "random"   # Each particle gets a random frame
```

## Blend Modes

Blend modes control how particle colours mix with whatever is behind them.

```python
from pyforge import BlendMode

emitter.blend_mode = BlendMode.ADDITIVE   # Bright, glowing look (fire, lasers)
emitter.blend_mode = BlendMode.ALPHA      # Standard transparency (smoke, dust)
emitter.blend_mode = BlendMode.MULTIPLY   # Darken underlying pixels (shadows)
```

`ADDITIVE` blending is the most popular choice for glowing effects because overlapping particles intensify the brightness rather than occluding each other.

## Emitter Lifetime and Cleanup

Emitters can be configured to self-destruct after a duration:

```python
emitter.emitter_life = 2.0   # Stop emitting after 2 seconds
emitter.auto_remove = True    # Remove from scene once all particles have died
```

This is especially handy for one-shot effects. Create the emitter, fire a burst, and let it clean itself up automatically without keeping a reference.

## Practical Tips

- Layer multiple emitters for complex effects. A campfire might combine a flame emitter (additive blend, fast particles) with a smoke emitter (alpha blend, slow particles rising higher).
- Use `emitter.simulation_space = "world"` if you want particles to stay in place when the emitter moves, or `"local"` if particles should follow the emitter.
- Profile with `pyforge.debug.particle_count()` to ensure you are not exceeding your performance budget. A few thousand particles per frame is typically fine on modern hardware.
