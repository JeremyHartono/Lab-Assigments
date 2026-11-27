"""Start the Lab 6 Tkinter application."""

if __package__:
    from .core.gui import launch
else:
    # Keep ``python main.py`` working when launched from the lab6 directory.
    from core.gui import launch


if __name__ == "__main__":
    launch()
