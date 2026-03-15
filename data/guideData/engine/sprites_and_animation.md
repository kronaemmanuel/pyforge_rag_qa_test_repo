# Working with Sprite and AnimatedSprite

Sprites are the visual workhorses of any 2D game built with PyForge. Whether you need a static image for a background prop or a fully animated character with dozens of frames, the `Sprite` and `AnimatedSprite` classes have you covered.

## Loading and Displaying a Sprite

The simplest way to get an image on screen is to create a `Sprite` and add it to your scene.

```python
from pyforge import Sprite

class Player(Sprite):
    def on_init(self):
        self.image = self.load_image("assets/player_idle.png")
        self.position = (100, 200)
```

`load_image` caches textures internally, so loading the same path multiple times does not duplicate GPU memory. The image is drawn centered on `self.position` by default; change the anchor with `self.anchor = (0, 0)` for top-left alignment.

## Positioning and Transforms

Every sprite exposes several transform properties:

```python
sprite.position = (200, 300)    # World-space coordinates
sprite.rotation = 45            # Degrees, counter-clockwise
sprite.scale = (2.0, 2.0)      # Horizontal and vertical scale
sprite.opacity = 0.8            # 0.0 fully transparent, 1.0 fully opaque
sprite.flip_x = True            # Mirror horizontally
sprite.flip_y = False           # Mirror vertically
```

All transforms are applied relative to the sprite's anchor point. When `flip_x` is set to `True`, the sprite is mirrored around the anchor, which is convenient for making a character face left or right without needing separate image assets.

### Z-Order

Sprites inherit the layer system from `GameObject`. Set `sprite.z_order` to control draw priority among objects on the same layer. A higher `z_order` means the sprite is drawn later (on top).

## Creating Animations with AnimatedSprite

For characters and objects that need frame-by-frame animation, use `AnimatedSprite`.

```python
from pyforge import AnimatedSprite, SpriteSheet

class Skeleton(AnimatedSprite):
    def on_init(self):
        sheet = SpriteSheet("assets/skeleton_sheet.png", frame_width=64, frame_height=64)

        self.add_animation("idle", sheet.frames(row=0, count=4), fps=6)
        self.add_animation("walk", sheet.frames(row=1, count=8), fps=12)
        self.add_animation("attack", sheet.frames(row=2, count=6), fps=10, loop=False)

        self.play("idle")
```

### SpriteSheet

`SpriteSheet` slices a single texture into uniform frames. You specify the pixel dimensions of each frame, and then extract rows or arbitrary rectangles:

```python
sheet.frames(row=0, count=4)            # First 4 frames on row 0
sheet.frames(row=1, start=2, count=3)   # Frames 2-4 on row 1
sheet.frame_at(col=5, row=3)            # Single frame at column 5, row 3
```

## Controlling Playback

`AnimatedSprite` provides full playback control:

```python
self.play("walk")          # Start the "walk" animation from the beginning
self.play("walk", resume=True)  # Continue from the current frame if already playing
self.stop()                # Pause on the current frame
self.reset()               # Jump back to frame 0 of the current animation
self.set_frame(3)          # Jump to a specific frame index
```

You can query the current state at any time:

```python
self.current_animation      # "walk"
self.current_frame          # 3
self.is_playing             # True / False
self.is_animation("attack") # True if "attack" is the active animation
```

### Playback Speed

Adjust the `speed_scale` property to slow down or speed up an animation without changing its defined FPS:

```python
self.speed_scale = 0.5   # Half speed
self.speed_scale = 2.0   # Double speed
```

## Frame Events

Sometimes you need game logic tied to a specific frame -- for example, spawning a projectile on the exact frame where a character's arm swings forward. PyForge supports frame event callbacks:

```python
self.add_animation("attack", frames, fps=10, loop=False)
self.on_frame("attack", frame=3, callback=self.spawn_projectile)
self.on_animation_end("attack", callback=self.return_to_idle)
```

`on_frame` fires when the animation reaches the specified frame index. `on_animation_end` fires when a non-looping animation completes its last frame. Both accept any callable, including lambdas or bound methods.

## Dynamic Sprite Construction

You do not always need image files. PyForge can generate sprites at runtime:

```python
from pyforge import Sprite, Surface, Color

surface = Surface(32, 32)
surface.fill(Color.RED)
surface.draw_circle(center=(16, 16), radius=12, color=Color.WHITE)

dot = Sprite()
dot.image = surface
```

This is useful for debug overlays, procedural art, or placeholder graphics during prototyping.

## Performance Considerations

- Use sprite sheets rather than individual image files to reduce texture swaps.
- Set `sprite.visible = False` instead of removing a sprite if you plan to show it again soon.
- For large numbers of identical sprites (bullets, particles), consider using `SpriteBatch` for hardware-instanced rendering.
