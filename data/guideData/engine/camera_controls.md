# Camera Usage in PyForge

The camera determines what portion of your game world is visible on screen. PyForge gives every scene a default `Camera` instance accessible via `self.camera`. You can reposition it, zoom in and out, rotate the view, and apply effects like screen shake -- all without moving your actual game objects.

## Following a Game Object

The most common camera behaviour is following the player character. Use the `follow` method to attach the camera to any game object:

```python
class PlatformScene(Scene):
    def on_start(self):
        self.player = Player(x=100, y=200)
        self.add(self.player)
        self.camera.follow(self.player)
```

The camera will smoothly track the target's position every frame. You can control the smoothing with the `lerp_speed` parameter:

```python
self.camera.follow(self.player, lerp_speed=0.1)   # Slow, cinematic tracking
self.camera.follow(self.player, lerp_speed=1.0)   # Instant snap to target
```

A `lerp_speed` of `0.1` means the camera closes 10% of the distance to the target each frame, creating a gentle drift. A value of `1.0` disables smoothing entirely.

### Offset

You can shift the camera's focus point relative to the target. This is useful for showing more of the world ahead of the player:

```python
self.camera.follow_offset = (0, -50)   # Look 50 pixels above the player
```

To dynamically adjust the offset (for example, looking further ahead when the player is running), update `follow_offset` in your scene's `on_update`.

## Setting Camera Bounds

Without bounds, the camera can scroll infinitely. For most games, you want to clamp it to the edges of your level:

```python
self.camera.set_bounds(
    left=0,
    top=0,
    right=tilemap.pixel_width,
    bottom=tilemap.pixel_height
)
```

The camera will never scroll past these limits. If the level is smaller than the viewport, the camera centers on the available space.

To remove bounds and allow free scrolling again:

```python
self.camera.clear_bounds()
```

## Zoom

Zoom lets you magnify or shrink the visible area. A zoom of `2.0` makes everything appear twice as large (showing half the world), while `0.5` shows twice as much.

```python
self.camera.zoom = 2.0     # Zoomed in
self.camera.zoom = 0.5     # Zoomed out
```

### Animated Zoom

For a smooth zoom transition, use `zoom_to`:

```python
self.camera.zoom_to(target=2.0, duration=0.5)   # Zoom in over half a second
```

The camera interpolates from its current zoom level to the target using an ease-out curve.

## Rotation

Rotating the camera tilts the entire rendered view around the camera's center point.

```python
self.camera.rotation = 15   # Tilt 15 degrees counter-clockwise
```

This is rarely used for standard gameplay but can create dramatic effects during cutscenes or to simulate a ship rocking on waves.

Like zoom, you can animate rotation:

```python
self.camera.rotate_to(target=0, duration=0.3)   # Smoothly return to level
```

## Screen-to-World Coordinate Conversion

When handling mouse input, the raw coordinates are in screen space. You need to convert them to world space to know which game object or tile the player clicked on.

```python
def on_mouse_click(self, screen_x, screen_y):
    world_x, world_y = self.camera.screen_to_world(screen_x, screen_y)
    clicked_tile = self.tilemap.get_tile_at_pixel("ground", world_x, world_y)
```

The inverse is also available:

```python
sx, sy = self.camera.world_to_screen(enemy.x, enemy.y)
```

Both methods account for the camera's position, zoom, and rotation automatically. This is critical for UI elements that need to be positioned relative to world objects (for example, drawing a health bar above an enemy).

## Screen Shake

Screen shake is a staple effect for conveying impacts, explosions, and dramatic moments. PyForge makes it a single method call:

```python
self.camera.shake(intensity=8, duration=0.3)
```

`intensity` is the maximum pixel offset applied in random directions each frame. `duration` controls how long the shake lasts; the intensity decays linearly to zero over this period.

### Shake Profiles

For more control, specify a decay curve:

```python
self.camera.shake(intensity=12, duration=0.5, decay="exponential")
```

Available decay modes:

| Mode | Behaviour |
|------|-----------|
| `linear` | Intensity decreases at a constant rate (default) |
| `exponential` | Sharp initial shake that tapers off quickly |
| `constant` | Full intensity for the entire duration, then stops abruptly |

You can stack multiple shakes. PyForge combines them by taking the maximum displacement at each frame, so triggering two shakes in quick succession feels natural rather than doubling the effect.

## Manual Camera Control

If you need full manual control instead of following a target, simply set the camera's position directly:

```python
self.camera.position = (500, 300)
```

Or pan smoothly to a destination:

```python
self.camera.pan_to(target=(500, 300), duration=1.0)
```

During a `pan_to`, the `follow` behaviour is temporarily suspended. Once the pan completes, following resumes automatically if a follow target was set.

## Multiple Cameras

For split-screen or minimap views, create additional cameras:

```python
from pyforge import Camera, Viewport

minimap_cam = Camera()
minimap_cam.zoom = 0.2
minimap_cam.position = self.player.position

minimap_viewport = Viewport(x=10, y=10, width=200, height=150)
self.add_camera(minimap_cam, viewport=minimap_viewport)
```

Each camera renders independently into its assigned viewport rectangle. The primary scene camera always renders into the full window unless you assign it a custom viewport as well.
