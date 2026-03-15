# Getting Started with PyForge

Welcome to PyForge, a lightweight Python game framework designed for rapid prototyping and full-scale 2D game development. This guide walks you through installation, project setup, and your very first PyForge application.

## Installation

PyForge is distributed through its own package index. Install it using pip:

```bash
pip install pyforge-engine
```

To verify the installation, run:

```bash
python -m pyforge --version
```

You should see output similar to `PyForge 4.2.0`. If you encounter import errors, make sure your Python version is 3.10 or newer, as PyForge relies on modern type-hint features and structural pattern matching.

## Creating Your First Project

PyForge ships with a scaffolding command that generates a ready-to-run project structure:

```bash
pyforge init my_game
cd my_game
```

This creates the following layout:

```
my_game/
    assets/
        sprites/
        sounds/
    scenes/
        main_scene.py
    config.toml
    main.py
```

- **assets/** holds all static resources such as images and audio files.
- **scenes/** contains your game scenes, each represented by a Python module.
- **config.toml** stores project metadata like window dimensions, title, and target frame rate.
- **main.py** is the entry point that boots the engine.

## Understanding the Base Class

Every PyForge application inherits from `pyforge.Base`. This class manages the game loop, initializes the renderer, and provides hooks for your logic:

```python
from pyforge import Base

class MyGame(Base):
    def on_ready(self):
        """Called once after the engine finishes initialization."""
        self.player_x = 100
        self.player_y = 200

    def on_update(self, dt: float):
        """Called every frame. dt is the elapsed time in seconds."""
        speed = 150  # pixels per second
        if self.input.is_held("move_right"):
            self.player_x += speed * dt

    def on_draw(self, canvas):
        """Called every frame after on_update to render visuals."""
        canvas.clear(color="#1a1a2e")
        canvas.draw_rect(self.player_x, self.player_y, 32, 32, color="#e94560")
```

The three core lifecycle methods are:

| Method | Purpose |
|---|---|
| `on_ready` | One-time setup when the game launches |
| `on_update` | Per-frame game logic, receives delta time |
| `on_draw` | Per-frame rendering onto the canvas |

## Hello-World Example

Here is a minimal complete program that opens a window and displays a greeting:

```python
from pyforge import Base

class HelloWorld(Base):
    def on_ready(self):
        self.label = self.ui.create_label(
            text="Hello, PyForge!",
            x=320,
            y=240,
            font_size=28,
            color="#ffffff"
        )

    def on_update(self, dt):
        pass

    def on_draw(self, canvas):
        canvas.clear(color="#0f3460")
        self.label.render(canvas)

if __name__ == "__main__":
    game = HelloWorld(title="Hello World", width=640, height=480)
    game.run()
```

Save this as `main.py` and execute it with `python main.py`. A 640 by 480 window will appear with white text centered on a dark blue background.

## Next Steps

Once you are comfortable with the basics, explore the other core guides:

- **Event System** -- learn how to decouple your game logic with publish-subscribe messaging.
- **Serialization** -- save and load game state effortlessly.
- **Vectors and Math** -- leverage `Vector2` for physics and movement calculations.

Happy forging!
