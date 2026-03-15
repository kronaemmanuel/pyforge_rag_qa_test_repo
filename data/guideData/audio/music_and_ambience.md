# Background Music and Ambience

Music sets the emotional tone of a game. PyForge's `Music` class provides streaming playback, looping controls, and smooth crossfade transitions so you can build dynamic soundscapes without loading entire tracks into memory at once.

## The Music Class

Unlike `Sound` objects (which decode fully into memory), a `Music` instance streams audio data from disk in small chunks. This makes it suitable for long tracks that would otherwise consume large amounts of RAM.

```python
from pyforge.audio import Music

battle_theme = Music("assets/audio/music/battle.ogg")
```

Supported formats are OGG and FLAC. WAV files work but are not recommended for music because of their large file size.

## Basic Playback

```python
battle_theme.play()          # start from the beginning
battle_theme.pause()         # pause without resetting position
battle_theme.resume()        # continue from where it paused
battle_theme.stop()          # stop and reset to the beginning
```

Check playback state at any time:

```python
if battle_theme.is_playing():
    print(f"Position: {battle_theme.position:.1f}s / {battle_theme.duration:.1f}s")
```

## Looping

By default, music tracks play once and stop. Enable looping to keep the track repeating:

```python
battle_theme.play(loop=True)
```

### Custom Loop Points

Many game soundtracks have an intro section that should only play once, followed by a body that loops. You can set custom loop boundaries:

```python
battle_theme.set_loop_points(start=12.5, end=120.0)  # in seconds
battle_theme.play(loop=True)
```

When playback reaches `120.0` seconds it jumps back to `12.5` seconds, skipping the intro on subsequent loops.

## Crossfade Transitions

Abrupt music changes are jarring. PyForge's `MusicManager` handles crossfading between tracks:

```python
from pyforge.audio import MusicManager

MusicManager.play(battle_theme, fade_in=1.5)
```

When you switch to a different track, the previous one fades out while the new one fades in:

```python
explore_theme = Music("assets/audio/music/explore.ogg")
MusicManager.play(explore_theme, fade_in=2.0, fade_out=2.0)
```

The `fade_out` parameter controls how long the currently playing track takes to silence. Both fades run in parallel by default.

### Crossfade Curves

You can change the shape of the fade curves:

```python
from pyforge.math import Easing

MusicManager.play(
    explore_theme,
    fade_in=2.0,
    fade_out=2.0,
    fade_in_curve=Easing.EASE_IN_QUAD,
    fade_out_curve=Easing.EASE_OUT_QUAD,
)
```

### Sequential Transitions

If you prefer the old track to finish fading out before the new one starts, set `overlap=False`:

```python
MusicManager.play(explore_theme, fade_in=1.0, fade_out=1.5, overlap=False)
```

## Seeking

Jump to a specific point in the track:

```python
battle_theme.seek(45.0)  # jump to 45 seconds
```

Seeking is sample-accurate for OGG files. You can combine seeking with fade-in for a smooth result:

```python
battle_theme.seek(30.0)
battle_theme.play(fade_in=0.5, loop=True)
```

## Volume Management

### Track-Level Volume

Each `Music` instance has its own volume:

```python
battle_theme.set_volume(0.7)
```

### Music Category Volume

All music tracks share the `"music"` audio category by default. Adjust it globally:

```python
from pyforge.audio import AudioManager

AudioManager.set_category_volume("music", 0.5)
```

The effective volume of a track is `master * category * track`.

### Dynamic Volume Ducking

A common technique is to lower the music volume when dialogue plays, then restore it:

```python
def on_dialogue_start():
    MusicManager.duck(volume=0.3, duration=0.5)

def on_dialogue_end():
    MusicManager.unduck(duration=0.8)
```

`duck` smoothly reduces the current music volume, and `unduck` restores it.

## Managing Multiple Tracks

Some games layer several music tracks on top of each other and blend between them based on gameplay intensity. PyForge supports this through `MusicStack`:

```python
from pyforge.audio import MusicStack

combat_stack = MusicStack()
combat_stack.add_layer("base", Music("assets/audio/music/combat_base.ogg"), volume=1.0)
combat_stack.add_layer("perc", Music("assets/audio/music/combat_perc.ogg"), volume=0.0)
combat_stack.add_layer("strings", Music("assets/audio/music/combat_strings.ogg"), volume=0.0)

combat_stack.play(loop=True)  # starts all layers synchronised
```

Blend layers in and out based on game state:

```python
def update_combat_intensity(intensity: float):
    """intensity ranges from 0.0 (calm) to 1.0 (full battle)."""
    combat_stack.set_layer_volume("perc", intensity, fade=0.5)
    combat_stack.set_layer_volume("strings", max(0.0, intensity - 0.4) / 0.6, fade=0.5)
```

All layers in a `MusicStack` remain synchronised -- they share a single transport clock, so they never drift apart even after long play sessions.

## Ambient Sound Beds

Ambience is similar to music but often uses shorter loops with randomised variation. You can treat ambient tracks exactly like music, or use the dedicated `AmbientBed` class for more control:

```python
from pyforge.audio import AmbientBed

forest_ambience = AmbientBed()
forest_ambience.add_loop("assets/audio/ambient/wind_loop.ogg", volume=0.4)
forest_ambience.add_loop("assets/audio/ambient/birds_loop.ogg", volume=0.25)
forest_ambience.add_oneshot_pool(
    sounds=["assets/audio/ambient/bird_call_1.ogg", "assets/audio/ambient/bird_call_2.ogg"],
    interval=(8.0, 20.0),  # random delay range in seconds
    volume=(0.15, 0.3),
    pan=(-0.6, 0.6),
)
forest_ambience.play(fade_in=3.0)
```

The `AmbientBed` manages multiple looping layers plus randomly triggered one-shot sounds, creating a rich, non-repetitive atmosphere.

## Responding to Scene Changes

A practical approach is to associate music and ambience with scenes:

```python
class ForestLevel(Scene):
    def on_enter(self):
        theme = Music("assets/audio/music/forest_theme.ogg")
        MusicManager.play(theme, fade_in=2.0, fade_out=2.0, loop=True)

        self.ambience = AmbientBed()
        self.ambience.add_loop("assets/audio/ambient/wind_loop.ogg", volume=0.3)
        self.ambience.play(fade_in=3.0)

    def on_exit(self):
        self.ambience.stop(fade_out=2.0)
        # MusicManager handles fading the theme when the next scene plays its own
```

## Tips

- Always use OGG for music files. The compressed format drastically reduces both disk space and memory compared to WAV.
- Keep crossfade durations between 1 and 3 seconds for most genres. Very fast fades sound abrupt; very slow fades can feel sluggish.
- When using `MusicStack`, ensure all layers have identical tempo and length so they loop seamlessly together.
- Test your music transitions during actual gameplay. A fade that sounds fine in isolation may feel wrong when paired with on-screen action.
