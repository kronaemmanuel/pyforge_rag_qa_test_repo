# Building Tile-Based Worlds with TileMap

Tilemaps let you construct large, structured game worlds out of small, reusable tiles. PyForge's `TileMap` system supports multiple layers, animated tiles, collision shapes, and efficient culling so that only visible tiles are drawn each frame.

## Core Concepts

A tilemap is composed of three things:

1. **Tileset** -- a texture atlas containing all tile images, plus metadata about each tile (collision shapes, animation frames, custom properties).
2. **Layers** -- ordered grids of tile IDs. Each layer is drawn independently, allowing you to separate background terrain from foreground decorations.
3. **TileMap** -- the container that owns the tileset, layers, and provides query methods for gameplay code.

## Loading a Tileset

Tilesets are defined in `.pyftiles` JSON files or can be built programmatically.

```python
from pyforge.tiles import TileSet

tileset = TileSet.load("assets/overworld.pyftiles")
```

A typical `.pyftiles` file references a PNG image and describes the tile grid:

```json
{
  "image": "overworld_tiles.png",
  "tile_width": 16,
  "tile_height": 16,
  "columns": 20,
  "tiles": {
    "3": { "collision": "full" },
    "7": { "collision": "slope_left" },
    "12": { "animation": [12, 13, 14, 13], "fps": 4 }
  }
}
```

Each tile is identified by its integer index. The `tiles` block is optional and only needed for tiles that have special behaviour.

## Creating Layers

Layers represent a single grid of tile indices. You can create them from 2D arrays or load them from map files.

```python
from pyforge.tiles import TileLayer

ground = TileLayer(name="ground", width=50, height=30, tileset=tileset)
ground.fill(tile_id=1)  # Fill every cell with grass

# Place specific tiles
ground.set_tile(x=10, y=5, tile_id=3)   # A stone block
ground.set_tile(x=11, y=5, tile_id=3)
```

### Loading from Map Editors

PyForge can import maps exported from popular open-source tile editors. Use the built-in loader:

```python
from pyforge.tiles import TileMap

tilemap = TileMap.load("assets/maps/level_01.json")
```

The loader reads the JSON and constructs all layers, object groups, and tileset references automatically.

## Building the TileMap

If you are constructing a map in code, assemble the layers into a `TileMap`:

```python
from pyforge.tiles import TileMap

tilemap = TileMap(tile_width=16, tile_height=16)
tilemap.add_layer(ground)
tilemap.add_layer(decorations)
tilemap.tileset = tileset
```

Then add the tilemap to your scene like any other game object:

```python
class WorldScene(Scene):
    def on_start(self):
        self.tilemap = TileMap.load("assets/maps/forest.json")
        self.add(self.tilemap)
```

## Coordinate Conversion

Games frequently need to convert between pixel coordinates and tile coordinates. `TileMap` provides helper methods:

```python
# Pixel position to tile coordinate
tile_x, tile_y = tilemap.pixel_to_tile(px=256, py=128)

# Tile coordinate to pixel position (top-left corner of the cell)
px, py = tilemap.tile_to_pixel(tile_x=10, tile_y=5)

# Get the tile ID at a pixel position
tile_id = tilemap.get_tile_at_pixel(layer="ground", px=256, py=128)
```

These methods respect the tilemap's own position and scale, so they work correctly even if the map has been scrolled or zoomed.

## Collision with Tiles

Tiles can carry collision metadata. Query it during gameplay:

```python
tile_id = tilemap.get_tile_at_pixel("ground", player.x, player.y + 1)
if tileset.get_property(tile_id, "collision") == "full":
    player.on_ground = True
```

For more complex needs, retrieve a list of collision rectangles in a region:

```python
rects = tilemap.get_collision_rects(
    layer="ground",
    region=(player.x - 32, player.y - 32, 64, 64)
)
for rect in rects:
    if player.hitbox.overlaps(rect):
        player.resolve_collision(rect)
```

## Debugging Tilemaps

Enable the debug overlay to visualize tile boundaries and collision shapes:

```python
tilemap.debug_draw = True              # Show grid lines
tilemap.debug_draw_collisions = True   # Highlight collision tiles in red
tilemap.debug_draw_coordinates = True  # Print tile (x,y) in each cell
```

These overlays are rendered on top of the tilemap and automatically disabled in release builds when `pyforge.DEBUG` is `False`.

## Performance Notes

- PyForge only draws tiles that intersect the current camera viewport. You do not need to manually cull off-screen tiles.
- Animated tiles are batched so that all tiles sharing the same animation frame are drawn in a single call.
- For extremely large maps (thousands of tiles on screen), consider splitting the world into chunks and loading them on demand using `TileMap.load_chunk()`.
