"""
COMP 1023 Lab 8: Maze Tester GUI
Interactive GUI for testing students' maze solver implementations.

Behavior:
- Single button "Test Your Solution": runs the student's function, reports feedback,
  and ALWAYS animates the returned path (even if wrong or empty).
- During animation:
  * If a move hits a wall/out-of-bounds → show error and stop.
  * If a move revisits a previously visited cell → show error and stop.
  * If the player reaches the goal (E) → compare steps/score with expected if available.
- The header shows expected shortest length and max score on a new line (N/A if not provided).
"""

import tkinter as tk
from tkinter import ttk, messagebox
from pathlib import Path
from types import ModuleType
import linecache
import math

import maze_core

# Colors
COLOR_WALL = "#2c3e50"
COLOR_OPEN = "#ecf0f1"
COLOR_START = "#27ae60"
COLOR_END = "#e74c3c"
COLOR_TELEPORT = "#3498db"      # base teleporter color
COLOR_TP_FROM = "#8e44ad"       # highlight for teleporter source (where you step on)
COLOR_TP_TO = "#16a085"         # highlight for teleporter destination (where you appear)
COLOR_VISITED = "#f39c12"
COLOR_PLAYER = "#9b59b6"
COLOR_DIGIT = "#34495e"

CELL_SIZE = 48
PADDING = 18
FONT_CELL = ("Consolas", 16, "bold")
FONT_UI = ("Segoe UI", 10)
ANIM_INTERVAL_MS = 260


class MazeTesterGUI(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("COMP1023 Lab 8 - Maze Pathfinding Tester")
        self.resizable(False, False)

        # State
        self.current_maze_name = 'easy'
        self.current_mode = 'shortest'  # 'shortest' or 'max_score'
        self.maze = None
        self.maze_data = None
        self.start = None
        self.end = None
        self.teleport_info = []
        self.player_pos = None
        self.visited = set()
        self.path = []
        self.path_index = 0
        self.executed_steps = 0
        self.is_animating = False
        self.animation_after_id = None
        self.current_score = 0
        self.character_images = {}
        self.character_image_size = None

        # Teleporter highlights (persist across the whole animation)
        self.tp_from_used = set()
        self.tp_to_used = set()

        # Last test meta (for end-of-animation messaging)
        self.last_found = None  # bool | None
        self.last_verdict = None

        # UI
        self._build_ui()
        self._load_maze()

    # ---------------- UI ----------------

    def _build_ui(self):
        control = tk.Frame(self, bg="#ecf0f1")
        control.pack(side=tk.TOP, fill=tk.X, padx=10, pady=10)

        # Mode
        tk.Label(control, text="Mode:", font=FONT_UI, bg="#ecf0f1").grid(row=0, column=0, padx=5, sticky="w")
        self.mode_var = tk.StringVar(value=self.current_mode)
        mode_frame = tk.Frame(control, bg="#ecf0f1")
        mode_frame.grid(row=0, column=1, padx=5, sticky="w")
        tk.Radiobutton(mode_frame, text="Part A: Shortest Path", value='shortest',
                       variable=self.mode_var, command=self._on_mode_change,
                       font=FONT_UI, bg="#ecf0f1").pack(side=tk.LEFT)
        tk.Radiobutton(mode_frame, text="Part B: Max Score", value='max_score',
                       variable=self.mode_var, command=self._on_mode_change,
                       font=FONT_UI, bg="#ecf0f1").pack(side=tk.LEFT, padx=10)

        # Maze select
        tk.Label(control, text="Maze:", font=FONT_UI, bg="#ecf0f1").grid(row=1, column=0, padx=5, pady=6, sticky="w")
        self.maze_titles = {
            data["name"]: maze_name
            for maze_name, data in maze_core.TEST_MAZES.items()
        }
        initial_title = maze_core.TEST_MAZES[self.current_maze_name]["name"]
        self.maze_var = tk.StringVar(value=initial_title)
        self.maze_combo = ttk.Combobox(control, textvariable=self.maze_var,
                                       values=list(self.maze_titles),
                                       state='readonly', width=36, font=FONT_UI)
        self.maze_combo.grid(row=1, column=1, padx=5, pady=6, sticky="w")
        self.maze_combo.bind('<<ComboboxSelected>>', lambda _e: self._load_maze())

        # Buttons (single action)
        btns = tk.Frame(control, bg="#ecf0f1")
        btns.grid(row=2, column=0, columnspan=2, pady=8)
        tk.Button(btns, text="Test Your Solution", width=18, font=FONT_UI, bg="#3498db", fg="white",
                  command=self._on_test_and_visualize).pack(side=tk.LEFT, padx=6)
        tk.Button(btns, text="Reset", width=12, font=FONT_UI, bg="#95a5a6", fg="white",
                  command=self._reset_visualization).pack(side=tk.LEFT, padx=6)

        # Info + canvas + status
        self.info_var = tk.StringVar(value="Select mode and maze, then click 'Test Your Solution'")
        tk.Label(self, textvariable=self.info_var, font=FONT_UI, fg="#2c3e50",
                 bg="white", wraplength=540, justify="left").pack(fill=tk.X, padx=10, pady=(2, 6))

        self.canvas_frame = tk.Frame(self, bg="white")
        self.canvas_frame.pack(padx=10, pady=10)
        self.canvas = None

        self.status_var = tk.StringVar(value="Position: - | Score: - | Steps: -")
        tk.Label(self, textvariable=self.status_var, font=FONT_UI,
                 fg="#7f8c8d", bg="white").pack(padx=10, pady=(0, 10))

    # --------------- Maze load/render ---------------

    def _load_maze(self):
        """Load and render the selected maze; parse S/E/teleport using student code."""
        self._reset_visualization(render=False)
        if self.canvas:
            self.canvas.destroy()
            self.canvas = None
        self.current_maze_name = self.maze_titles.get(
            self.maze_var.get(), self.current_maze_name
        )
        self.maze_var.set(maze_core.TEST_MAZES[self.current_maze_name]["name"])
        self.start = None
        self.end = None
        self.teleport_info = []
        self.player_pos = None
        self.status_var.set("Position: - | Score: - | Steps: -")
        try:
            self.maze, self.maze_data = maze_core.get_test_maze(self.current_maze_name)
        except Exception as e:
            messagebox.showerror("Load Maze Error", f"Failed to load maze '{self.current_maze_name}':\n{e}")
            return

        # Parse using student's parser
        try:
            self._reload_solver()
            parsed = maze_solver.parse_maze(self.maze)
            if parsed is None:
                self.info_var.set("Start with Task 1: implement parse_maze(), save, then click Test Your Solution.")
                return False
            if not isinstance(parsed, tuple) or len(parsed) != 3:
                raise ValueError("parse_maze must return (start, end, teleport_info)")
            self.start, self.end, self.teleport_info = parsed
            if not isinstance(self.start, list) or not isinstance(self.end, list):
                raise ValueError("Implement parse_maze first: start and end must be [x, y] lists")
            if not isinstance(self.teleport_info, list):
                raise ValueError("teleport_info must be a list of valid pairs")
            self._check_parser_result()
        except NotImplementedError:
            self.start = self.end = None
            self.info_var.set("Start with Task 1: implement parse_maze(), save, then click Test Your Solution.")
            return False
        except Exception as e:
            self.start = self.end = None
            self.teleport_info = []
            self.info_var.set(f"Complete Task 1 in maze_solver.py: {e}")
            messagebox.showerror("Parse Error", f"Error loading or running parse_maze:\n{maze_core.format_solver_error(e)}")
            return False

        self._reset_visualization()
        self._create_canvas()
        self._render_maze()

        # Show expected metrics on a new line
        exp_len = self.maze_data.get('shortest_length')
        exp_score = self.maze_data.get('max_score')
        len_str = "N/A" if exp_len is None else str(exp_len)
        score_str = "N/A" if exp_score is None else str(exp_score)
        mode_name = "Shortest Path" if self.current_mode == 'shortest' else "Maximum Score"
        self.info_var.set(
            f"Loaded: {self.maze_data['name']} | Mode: {mode_name}\n"
            f"Expected length: {len_str} | Expected score: {score_str}. "
            f"Click 'Test Your Solution'."
        )

        return True

    def _reload_solver(self):
        """Read the saved source directly, without stale bytecode or old definitions."""
        global maze_solver
        source = Path(__file__).resolve().with_name('maze_solver.py')
        linecache.checkcache(str(source))
        updated = ModuleType('maze_solver')
        updated.__file__ = str(source)
        exec(compile(source.read_bytes(), str(source), 'exec'), updated.__dict__)
        maze_solver = updated

    def _check_parser_result(self):
        """Reject malformed or incomplete map information before drawing it."""
        height, width = len(self.maze), len(self.maze[0])

        def check_position(position, expected_cell):
            if not isinstance(position, list) or len(position) != 2:
                raise ValueError("Positions must be [x, y] lists")
            if any(type(coordinate) is not int for coordinate in position):
                raise ValueError("Coordinates must be integers")
            column, row = position
            if not (0 <= column < width and 0 <= row < height):
                raise ValueError(f"Position {position} is outside the maze")
            if self.maze[row][column] != expected_cell:
                raise ValueError(f"Position {position} must point to {expected_cell}")

        check_position(self.start, 'S')
        check_position(self.end, 'E')
        labels = []
        for pair in self.teleport_info:
            if not isinstance(pair, list) or len(pair) != 3:
                raise ValueError("Each teleporter must be [letter, [x1, y1], [x2, y2]]")
            letter = pair[0]
            if not isinstance(letter, str) or len(letter) != 1 or not ('A' <= letter <= 'Z') or letter in ('S', 'E'):
                raise ValueError("Teleporter labels must be A-Z, excluding S and E")
            check_position(pair[1], letter)
            check_position(pair[2], letter)
            if pair[1] == pair[2] or letter in labels:
                raise ValueError("A teleporter must have two different cells and be listed once")
            if sum(row.count(letter) for row in self.maze) != 2:
                raise ValueError(f"{letter} is not a valid pair: it must appear exactly twice")
            labels.append(letter)
        for letter in set(cell for row in self.maze for cell in row):
            if 'A' <= letter <= 'Z' and letter not in ('S', 'E'):
                if sum(row.count(letter) for row in self.maze) == 2 and letter not in labels:
                    raise ValueError(f"The paired teleporter {letter} is missing from teleport_info")

    def _create_canvas(self):
        if self.canvas:
            self.canvas.destroy()
        h = len(self.maze)
        w = len(self.maze[0])
        max_width = max(320, min(1000, self.winfo_screenwidth() - 100))
        max_height = max(300, min(620, self.winfo_screenheight() - 320))
        width_cell = (max_width - 2 * PADDING) // w
        height_cell = (max_height - 2 * PADDING) // h
        self.cell_size = max(20, min(CELL_SIZE, width_cell, height_cell))
        self._load_character_images()
        cw = w * self.cell_size + 2 * PADDING
        ch = h * self.cell_size + 2 * PADDING
        self.canvas = tk.Canvas(self.canvas_frame, width=cw, height=ch, bg="white", highlightthickness=0)
        self.canvas.pack()

    def _load_character_images(self):
        """Load scaled character sprites for the current maze cell size."""
        if self.character_image_size == self.cell_size:
            return

        characters_dir = Path(__file__).resolve().parent / "characters"
        source_image = tk.PhotoImage(file=characters_dir / "chiikawa.png")
        scale = max(
            1,
            math.ceil(
                max(
                    source_image.width(),
                    source_image.height(),
                )
                / max(1, self.cell_size - 8)
            ),
        )
        self.character_images = {}
        for name in ("chiikawa", "hachiware"):
            image_path = characters_dir / f"{name}.png"
            image = tk.PhotoImage(file=image_path)
            self.character_images[name] = image.subsample(scale, scale)
        del source_image
        self.character_image_size = self.cell_size

    def _render_maze(self):
        if not self.canvas or not self.maze:
            return
        self.canvas.delete("all")
        h = len(self.maze)
        w = len(self.maze[0])

        for y in range(h):
            for x in range(w):
                x0 = PADDING + x * self.cell_size
                y0 = PADDING + y * self.cell_size
                x1 = x0 + self.cell_size
                y1 = y0 + self.cell_size
                cell = self.maze[y][x]

                # base color
                if cell == '#':
                    color = COLOR_WALL
                elif cell == 'S':
                    color = COLOR_START
                elif cell == 'E':
                    color = COLOR_END
                elif any([x, y] in pair[1:] for pair in self.teleport_info):
                    color = COLOR_TELEPORT
                else:
                    color = COLOR_OPEN

                self.canvas.create_rectangle(x0, y0, x1, y1, fill=color, outline="#bdc3c7", width=2)

                # visited overlay
                if (x, y) in self.visited and (x, y) not in [tuple(self.start), tuple(self.end)]:
                    self.canvas.create_rectangle(x0 + 3, y0 + 3, x1 - 3, y1 - 3,
                                                 fill=COLOR_VISITED, outline="", stipple="gray50")

                # persistent teleporter highlights
                if (x, y) in self.tp_from_used:
                    self.canvas.create_rectangle(x0 + 4, y0 + 4, x1 - 4, y1 - 4,
                                                 outline=COLOR_TP_FROM, width=4)
                if (x, y) in self.tp_to_used:
                    self.canvas.create_rectangle(x0 + 6, y0 + 6, x1 - 6, y1 - 6,
                                                 outline=COLOR_TP_TO, width=4)

                # text
                if cell.isdigit():
                    self.canvas.create_text((x0 + x1) // 2, (y0 + y1) // 2,
                                            text=cell, font=FONT_CELL, fill=COLOR_DIGIT)
                elif cell.isupper():
                    self.canvas.create_text((x0 + x1) // 2, (y0 + y1) // 2,
                                            text=cell, font=FONT_CELL,
                                            fill=COLOR_DIGIT if color == COLOR_OPEN else "white")
                if cell == 'E':
                    self.canvas.create_image(
                        (x0 + x1) // 2,
                        (y0 + y1) // 2,
                        image=self.character_images["hachiware"],
                    )

        # player
        if self.player_pos:
            px, py = self.player_pos
            px0 = PADDING + px * self.cell_size
            py0 = PADDING + py * self.cell_size
            px1 = px0 + self.cell_size
            py1 = py0 + self.cell_size
            self.canvas.create_image(
                (px0 + px1) // 2,
                (py0 + py1) // 2,
                image=self.character_images["chiikawa"],
            )

        self.status_var.set(
            f"Position: {self.player_pos or '-'} | Score: {self.current_score} | Steps: {self.executed_steps}"
        )

    # --------------- Events ---------------

    def _on_mode_change(self):
        self.current_mode = self.mode_var.get()
        self._load_maze()

    def _on_test_and_visualize(self):
        """Run student's function and always animate the returned path."""
        if not self._load_maze():
            return

        try:
            if self.current_mode == 'shortest':
                result = maze_solver.find_shortest_path_dfs(self.maze, self.start, self.end, self.teleport_info)
            else:
                result = maze_solver.find_max_score_path(self.maze, self.start, self.end, self.teleport_info)

            self.last_verdict = maze_core.evaluate_result(
                self.maze, self.start, self.end, self.teleport_info,
                result, self.current_mode, self.maze_data
            )
            self.last_found = result[0]
            self.path = self.last_verdict['path'][:]
            self.info_var.set(self.last_verdict['message'] + " Showing the returned path.")

            # Start animation
            self.is_animating = True
            if len(self.path) == 0:
                self._finalize_animation(completed=False, reason="Empty path")
                return
            self._animate_step()

        except NotImplementedError:
            task = "Task 2: dfs_helper_shortest" if self.current_mode == 'shortest' else "Task 3: dfs_helper_max_score"
            self.info_var.set(f"Complete {task}, save the file, then test again.")
            messagebox.showinfo("Not Implemented", f"{task} is not implemented yet.")
        except Exception as error:
            messagebox.showerror("Error", f"Error during testing:\n{maze_core.format_solver_error(error)}")

    # --------------- Animation ---------------

    def _animate_step(self):
        """Animate one step; stop on error or reaching goal."""
        self.animation_after_id = None
        if not self.is_animating:
            return
        if self.path_index >= len(self.path):
            self.is_animating = False
            self._finalize_animation(completed=True, reason=None)
            return

        move = self.path[self.path_index]

        # Validate direction token
        if move not in maze_core.DELTA:
            self.is_animating = False
            self._render_maze()
            messagebox.showerror("Invalid Move", f"Invalid direction '{move}' at step {self.path_index}.")
            self.info_var.set(f"Animation stopped: invalid direction at step {self.path_index}.")
            return

        # Compute next step with teleporter awareness (to color from/to)
        dx, dy = maze_core.DELTA[move]
        x, y = self.player_pos
        nx, ny = x + dx, y + dy

        height = len(self.maze)
        width = len(self.maze[0])

        # Bounds and wall checks
        if not (0 <= ny < height and 0 <= nx < width) or self.maze[ny][nx] == '#':
            self.is_animating = False
            self._render_maze()
            messagebox.showerror("Hit Wall", f"Hit wall or out of bounds at step {self.path_index} with move '{move}'.")
            self.info_var.set(f"Animation stopped: hit wall/out of bounds at step {self.path_index}.")
            return

        entry_pos = [nx, ny]
        final_pos = entry_pos
        # Teleport highlight if applicable (persist highlight)
        for pair in self.teleport_info:
            if final_pos in pair[1:]:
                src = final_pos
                dst = pair[2] if final_pos == pair[1] else pair[1]
                # store highlights as tuples for set membership and rendering
                self.tp_from_used.add(tuple(src))
                self.tp_to_used.add(tuple(dst))
                final_pos = dst
                break

        # Revisit check for the entered cell and the teleporter destination.
        if tuple(entry_pos) in self.visited or tuple(final_pos) in self.visited:
            repeated_pos = entry_pos if tuple(entry_pos) in self.visited else final_pos
            self.is_animating = False
            self._render_maze()
            messagebox.showerror("Revisited Cell", f"Revisited cell {repeated_pos} at step {self.path_index}.")
            self.info_var.set(f"Animation stopped: revisited cell {repeated_pos} at step {self.path_index}.")
            return

        # Apply move
        self.player_pos = final_pos
        self.visited.add(tuple(entry_pos))
        self.visited.add(tuple(final_pos))
        self.executed_steps += 1
        fx, fy = final_pos
        cell = self.maze[fy][fx]
        if cell.isdigit():
            self.current_score += int(cell)

        self.path_index += 1
        self._render_maze()

        # Stop immediately if reached goal
        if self.player_pos == self.end:
            self.is_animating = False
            self._finalize_animation(completed=True, reason="Reached goal")
            return

        self.animation_after_id = self.after(ANIM_INTERVAL_MS, self._animate_step)

    def _finalize_animation(self, completed, reason):
        """Show the verdict for the complete result, then refresh the display."""
        self.is_animating = False
        if self.last_verdict is not None:
            title = self.last_verdict['title']
            message = self.last_verdict['message']
            self.info_var.set(message)
            notify = messagebox.showinfo if title == 'Correct' else messagebox.showwarning
            notify(title, message)

        # status refresh
        self._render_maze()

    # --------------- Helpers ---------------

    def _reset_visualization(self, render: bool = True):
        """Reset animation state and (optionally) redraw."""
        if self.animation_after_id is not None:
            self.after_cancel(self.animation_after_id)
            self.animation_after_id = None
        self.player_pos = self.start
        self.path = []
        self.last_found = None
        self.last_verdict = None
        self.visited = set([tuple(self.start)]) if self.start else set()
        self.path_index = 0
        self.executed_steps = 0
        self.is_animating = False
        self.current_score = 0
        self.tp_from_used.clear()
        self.tp_to_used.clear()
        if render and self.canvas:
            self._render_maze()
            self.info_var.set("Reset. Save your code, then click Test Your Solution.")


def main():
    print("=" * 60)
    print("COMP 1023 Lab 8 - Maze Pathfinding Tester")
    print("=" * 60)
    print("Starting GUI...")
    print("Make sure you have implemented parse_maze() first!\n")

    app = MazeTesterGUI()
    app.mainloop()


if __name__ == "__main__":
    main()
