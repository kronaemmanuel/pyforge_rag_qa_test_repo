# Spatial Audio

Spatial audio makes sounds feel like they originate from specific locations in the game world. Footsteps behind the player, an explosion to the left, a waterfall growing louder as you approach -- all of these rely on 3D audio positioning. PyForge's `SpatialAudio` system handles panning, distance attenuation, and directional filtering so you can place sounds in your scene with minimal effort.

## Overview

The spatial audio pipeline has two main concepts:

1. **Listener** -- represents the player's "ears." Usually attached to the camera or the player character.
2. **SpatialSource** -- a point in world space that emits sound. You attach one to any game object that should produce positioned audio.

The engine continuously calculates the relative position of each source to the listener and adjusts volume, stereo panning, and optional filtering in real time.

## Setting Up the Listener

Before any spatial sound will work, you need to register a listener:

```python
from pyforge.audio import SpatialAudio

SpatialAudio.set_listener(camera.transform)
```

The listener needs a `Transform` (or any object with `position` and `forward` attributes). PyForge updates the listener's orientation every frame automatically.

For split-screen multiplayer, you can register up to four listeners:

```python
SpatialAudio.set_listener(player1_cam.transform, index=0)
SpatialAudio.set_listener(player2_cam.transform, index=1)
```

Each listener produces an independent stereo mix. How those mixes reach the players depends on your output configuration (separate headphone channels, for example).

## Attaching Sounds to Game Objects

The `SpatialSource` component makes a game object emit 3D audio:

```python
from pyforge.audio import SpatialSource, Sound

torch_crackle = Sound.load("assets/audio/sfx/fire_crackle.ogg")

class WallTorch(GameObject):
    def on_create(self):
        self.audio = SpatialSource()
        self.audio.set_sound(torch_crackle, loop=True)
        self.audio.play()
        self.add_component(self.audio)
```

Because `SpatialSource` is a component, it automatically follows the game object's position and rotation each frame.

### One-Shot Spatial Effects

For short, fire-and-forget sounds at a position, use the convenience function:

```python
SpatialAudio.play_at(
    sound=explosion_sfx,
    position=Vec3(40, 0, -12),
    volume=1.0,
    category="sfx",
)
```

This creates a temporary source, plays the sound, and cleans up automatically when finished.

## Distance Models

Distance models control how volume decreases as the listener moves away from a source. PyForge supports three models:

### Linear

Volume drops linearly between a minimum and maximum distance:

```python
source.distance_model = "linear"
source.min_distance = 2.0    # full volume within this radius
source.max_distance = 50.0   # silent beyond this distance
```

### Inverse (Default)

Volume follows an inverse-distance curve, producing a natural roll-off:

```python
source.distance_model = "inverse"
source.min_distance = 1.0
source.max_distance = 100.0
source.rolloff_factor = 1.0  # higher values = faster falloff
```

The formula is: `gain = min_distance / (min_distance + rolloff_factor * (distance - min_distance))`

### Exponential

Volume decays exponentially, which can feel more dramatic:

```python
source.distance_model = "exponential"
source.min_distance = 1.0
source.max_distance = 80.0
source.rolloff_factor = 2.0
```

### Choosing a Model

| Model | Best for |
|-------|----------|
| Linear | Predictable, easy-to-tune results. Good for UI-triggered spatial cues. |
| Inverse | General-purpose. Sounds natural for most environments. |
| Exponential | Large outdoor environments where distant sounds should drop off quickly. |

## Audio Cones

By default, a `SpatialSource` emits sound equally in all directions (omnidirectional). For directional sources -- a loudspeaker, a character's voice, a jet engine exhaust -- you can define an audio cone:

```python
source.set_cone(
    inner_angle=60,    # degrees -- full volume within this cone
    outer_angle=120,   # degrees -- volume transitions to outer_gain between inner and outer
    outer_gain=0.2,    # volume multiplier outside the outer cone
)
```

The cone is oriented along the game object's forward vector. Sounds heard from behind the source will be attenuated to `outer_gain`.

### Visualising Cones

During development, you can draw debug cones in the scene:

```python
source.debug_draw = True  # renders cone wireframe in the editor and debug builds
```

## Doppler Effect

PyForge can simulate pitch changes caused by relative movement between the source and the listener:

```python
SpatialAudio.set_doppler_factor(1.0)   # 1.0 = realistic, 0.0 = disabled
SpatialAudio.set_speed_of_sound(343.0) # metres per second
```

The doppler effect is most noticeable on fast-moving objects like racing vehicles or projectiles. For slower-paced games you can usually leave it disabled to avoid subtle pitch wobble.

## Reverb Zones

You can place reverb volumes in the world to simulate different acoustic environments:

```python
from pyforge.audio import ReverbZone

cave_reverb = ReverbZone(
    bounds=AABB(Vec3(0, 0, 0), Vec3(30, 10, 30)),
    preset="cave",       # built-in presets: "room", "hall", "cave", "outdoor", "bathroom"
    wet_mix=0.6,
    decay_time=2.8,
)
scene.add(cave_reverb)
```

When the listener enters the zone, spatial sounds are processed through the reverb. Overlapping zones blend based on the listener's position within each volume.

### Custom Reverb Parameters

If the presets do not fit, configure individual parameters:

```python
custom_reverb = ReverbZone(
    bounds=my_bounds,
    decay_time=1.4,
    density=0.8,
    diffusion=0.9,
    wet_mix=0.45,
    high_frequency_decay_ratio=0.6,
)
```

## Mobile Platform Limitations

Spatial audio works on all platforms, but mobile devices have specific constraints to be aware of:

### Voice Count

Mobile hardware typically supports fewer simultaneous voices than desktop. PyForge automatically lowers the voice limit on mobile:

- Desktop default: 32 voices
- Mobile default: 16 voices

You can override this, but exceeding the hardware limit causes voice stealing with potential audible popping:

```python
if Platform.is_mobile():
    AudioManager.configure(max_voices=16)
```

### HRTF Not Available

Head-related transfer function (HRTF) processing, which provides more immersive 3D positioning over headphones, is not available on most mobile chipsets. PyForge falls back to simple stereo panning automatically.

### Audio Session Interruptions

On mobile, the operating system can suspend your audio session (incoming call, notification, switching apps). Handle this gracefully:

```python
from pyforge.audio import AudioManager

def on_audio_interrupted():
    game.pause()

def on_audio_resumed():
    game.resume()

AudioManager.on_interrupted.connect(on_audio_interrupted)
AudioManager.on_resumed.connect(on_audio_resumed)
```

### Battery Considerations

Spatial audio processing consumes more CPU than flat stereo. On mobile, consider:

- Using the `linear` distance model (cheapest to compute).
- Reducing `max_voices` during battery-saver mode.
- Disabling reverb zones on low-end devices.

```python
if Platform.is_low_end_mobile():
    SpatialAudio.disable_reverb()
    AudioManager.configure(max_voices=8)
```

## Practical Example

Here is a complete setup for an outdoor scene with a river, a campfire, and ambient wildlife:

```python
from pyforge.audio import SpatialSource, SpatialAudio, Sound, ReverbZone

SpatialAudio.set_listener(player_camera.transform)

# --- River ---
river_source = SpatialSource()
river_source.set_sound(Sound.load("assets/audio/ambient/river_loop.ogg"), loop=True)
river_source.distance_model = "inverse"
river_source.min_distance = 3.0
river_source.max_distance = 60.0
river_source.play()
river_object.add_component(river_source)

# --- Campfire ---
fire_source = SpatialSource()
fire_source.set_sound(Sound.load("assets/audio/sfx/campfire.ogg"), loop=True)
fire_source.distance_model = "inverse"
fire_source.min_distance = 1.5
fire_source.max_distance = 25.0
fire_source.play()
campfire_object.add_component(fire_source)

# --- Cave nearby ---
cave_reverb = ReverbZone(
    bounds=AABB(Vec3(50, 0, 20), Vec3(70, 8, 40)),
    preset="cave",
    wet_mix=0.55,
)
scene.add(cave_reverb)
```

As the player walks through this scene, the river and campfire sounds pan and attenuate naturally, and entering the cave adds reverb to all spatial audio. This creates an immersive soundscape with very little code.

## Summary

| Feature | Key Class / Function |
|---------|---------------------|
| Listener setup | `SpatialAudio.set_listener()` |
| Positional sound source | `SpatialSource` component |
| One-shot at position | `SpatialAudio.play_at()` |
| Distance attenuation | `distance_model`, `min_distance`, `max_distance` |
| Directional sound | `SpatialSource.set_cone()` |
| Environment reverb | `ReverbZone` |
| Doppler effect | `SpatialAudio.set_doppler_factor()` |
