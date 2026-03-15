# Sound Playback Basics

Audio is a critical part of any game experience. PyForge's audio subsystem is built around the `AudioManager` singleton, which handles device initialisation, resource loading, and playback control. This guide covers the essentials of playing sound effects in your game.

## AudioManager Initialisation

The `AudioManager` is created automatically when the engine starts, but you can configure it before the first frame:

```python
from pyforge.audio import AudioManager

AudioManager.configure(
    sample_rate=44100,
    channels=2,          # stereo
    buffer_size=1024,     # in samples; lower = less latency, higher CPU
    max_voices=32,        # simultaneous sounds
)
```

You rarely need to change these defaults. If you do not call `configure`, PyForge uses `44100 Hz`, stereo, `1024`-sample buffer, and `32` voices.

To verify that the audio backend initialised successfully:

```python
if AudioManager.is_ready():
    print("Audio backend:", AudioManager.backend_name())
```

## Loading Sounds

Before a sound can be played it must be loaded into memory. PyForge supports WAV, OGG, and FLAC formats.

```python
from pyforge.audio import Sound

jump_sfx = Sound.load("assets/audio/sfx/jump.ogg")
coin_sfx = Sound.load("assets/audio/sfx/coin.wav")
```

`Sound.load` returns a `Sound` handle that can be reused for multiple playback calls. The audio data is decoded once and kept in memory.

### Asynchronous Loading

For large sound banks, use `Sound.load_async` to avoid blocking the main thread:

```python
async def preload_sounds():
    sounds = await Sound.load_async([
        "assets/audio/sfx/jump.ogg",
        "assets/audio/sfx/coin.wav",
        "assets/audio/sfx/explosion.ogg",
        "assets/audio/sfx/hit.ogg",
    ])
    return {s.name: s for s in sounds}
```

### Sound Groups

Organise related sounds with a `SoundBank`:

```python
from pyforge.audio import SoundBank

ui_sounds = SoundBank("ui")
ui_sounds.add("click", "assets/audio/ui/click.ogg")
ui_sounds.add("hover", "assets/audio/ui/hover.ogg")
ui_sounds.add("error", "assets/audio/ui/error.ogg")

ui_sounds.play("click")
```

## Playing One-Shot Effects

The simplest way to play a sound is the `play` method:

```python
jump_sfx.play()
```

This fires the sound once and forgets about it. You do not need to manage the lifetime -- the engine reclaims the voice automatically when the sound finishes.

### Play Parameters

You can customise each play call:

```python
jump_sfx.play(
    volume=0.8,       # 0.0 (silent) to 1.0 (full)
    pitch=1.2,        # 1.0 = normal, 2.0 = octave up, 0.5 = octave down
    pan=-0.3,         # -1.0 (left) to 1.0 (right), 0.0 = centre
    delay=0.1,        # seconds before playback starts
)
```

The `play` method returns a `VoiceHandle` that lets you modify the sound while it is playing:

```python
voice = explosion_sfx.play(volume=1.0)
voice.set_volume(0.5)   # duck mid-playback
voice.stop()             # cut immediately
voice.stop(fade=0.3)     # fade out over 0.3 seconds
```

## Volume and Pitch

### Master, Category, and Sound Volume

PyForge uses a three-tier volume hierarchy:

1. **Master volume** -- global multiplier for all audio.
2. **Category volume** -- per-category multiplier (e.g., SFX, Music, Voice).
3. **Sound volume** -- per-playback multiplier.

The final output volume is `master * category * sound`.

```python
AudioManager.set_master_volume(0.9)
AudioManager.set_category_volume("sfx", 0.7)

# This sound plays at 0.9 * 0.7 * 0.8 = 0.504 effective volume
jump_sfx.play(volume=0.8, category="sfx")
```

### Pitch Shifting

Pitch is specified as a multiplier. Useful for adding variation to repetitive sounds:

```python
import random

def play_footstep():
    footstep_sfx.play(pitch=random.uniform(0.9, 1.1))
```

Extreme pitch values (below `0.25` or above `4.0`) may produce artefacts depending on the audio backend.

## Sound Pooling

When many instances of the same sound play in quick succession (e.g., rapid gunfire), you can end up with unpleasant stacking. Sound pooling limits concurrent instances:

```python
gunshot = Sound.load("assets/audio/sfx/gunshot.ogg")
gunshot.set_pool_size(4)  # max 4 simultaneous instances
```

When a fifth instance tries to play, the oldest active instance is stopped to make room.

### Steal Policies

You can control which voice is replaced when the pool is full:

```python
gunshot.set_pool_size(4, steal_policy="oldest")    # default
gunshot.set_pool_size(4, steal_policy="quietest")   # replace the lowest-volume instance
gunshot.set_pool_size(4, steal_policy="none")        # deny the new play request
```

## Unloading Sounds

When a sound is no longer needed (e.g., after leaving a level), free the memory:

```python
jump_sfx.unload()
```

Or unload an entire `SoundBank`:

```python
ui_sounds.unload_all()
```

Attempting to play an unloaded sound logs a warning and produces silence.

## Practical Example

Below is a small helper class that manages common player sound effects:

```python
from pyforge.audio import Sound, AudioManager
import random

class PlayerAudio:
    def __init__(self):
        self.jump = Sound.load("assets/audio/sfx/jump.ogg")
        self.land = Sound.load("assets/audio/sfx/land.ogg")
        self.footsteps = [
            Sound.load(f"assets/audio/sfx/step_{i}.ogg") for i in range(4)
        ]
        for s in self.footsteps:
            s.set_pool_size(2)

    def play_jump(self):
        self.jump.play(volume=0.9, pitch=random.uniform(0.95, 1.05), category="sfx")

    def play_land(self, impact_strength: float):
        vol = min(1.0, 0.4 + impact_strength * 0.6)
        self.land.play(volume=vol, category="sfx")

    def play_footstep(self):
        step = random.choice(self.footsteps)
        step.play(volume=0.5, pitch=random.uniform(0.9, 1.1), category="sfx")
```

With these fundamentals covered, you can move on to background music, spatial audio, or the real-time audio effects pipeline.
