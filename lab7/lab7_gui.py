# =============================================================================
# COMP 1023 - Lab 7: Functions (Mickey's Music Adventure)
# Tkinter Visualizer (shared student/staff tester)
# =============================================================================

from __future__ import annotations

import importlib
import json
from pathlib import Path
from typing import Any

import tkinter as tk
from tkinter import ttk, messagebox

# -----------------------------------------------------------------------------
# Configuration (read-only for students)
# -----------------------------------------------------------------------------

MODULE_NAME = (
    "lab7_solution"
    if (Path(__file__).resolve().parent / "lab7_solution.py").is_file()
    else "lab7"
)
TESTCASE_DIR = "testcases_all" if MODULE_NAME == "lab7_solution" else "testcases_public"

# -----------------------------------------------------------------------------
# Utilities
# -----------------------------------------------------------------------------

def _project_root() -> Path:
    """Return the directory that contains this .py file."""
    return Path(__file__).resolve().parent

def _case_path(case_no: str, kind: str) -> Path:
    folder = _project_root() / TESTCASE_DIR
    return folder / f"{kind}{case_no}.txt"

def _available_cases() -> list[str]:
    folder = _project_root() / TESTCASE_DIR
    if not folder.exists():
        return []
    case_set: set[str] = set()
    for p in folder.glob("input*.txt"):
        case_no = p.stem[len("input"):]
        if case_no.isdigit():
            case_set.add(case_no)
    return sorted(case_set, key=int)

def _available_grids() -> list[str]:
    folder = _project_root() / "grids"
    if not folder.exists():
        return []
    return sorted([p.name for p in folder.glob("*.txt")])

def _load_json_text(path: Path) -> Any:
    try:
        text = path.read_text(encoding="utf-8")
    except FileNotFoundError:
        raise FileNotFoundError(f"File not found: {path}") from None
    try:
        return json.loads(text)
    except json.JSONDecodeError as e:
        raise ValueError(f"Invalid JSON in {path.name}: {e}") from None

def _fetch_grid(data: dict) -> list[list[int]]:
    grid_file = data.get("grid_file")
    if grid_file:
        path = _project_root() / grid_file
        if path.exists():
            return _load_json_text(path)
    return data.get("grid", [])

def _pretty(obj: Any) -> str:
    return json.dumps(obj, indent=2, ensure_ascii=False)

def _format_grid_compact(grid: list[list[int]]) -> str:
    """Formats a 2D list into a more compact JSON string."""
    formatted_rows = []
    for row in grid:
        # Convert each row to a string like "[0, 0, 1, 0, 3]"
        formatted_row = "[" + ", ".join(str(item) for item in row) + "]"
        formatted_rows.append(formatted_row)
    
    # Combine the formatted rows
    return "[\n  " + ",\n  ".join(formatted_rows) + "\n]"

def _import_student_module():
    try:
        return importlib.import_module(MODULE_NAME)
    except Exception as e:
        raise ImportError(
            f"Cannot import {MODULE_NAME}.\n\n"
            f"Original error: {e}"
        ) from None

# -----------------------------------------------------------------------------
# GUI
# -----------------------------------------------------------------------------

class Lab7App(tk.Tk):
    def __init__(self):
        super().__init__()

        self.title("COMP 1023 Lab 7 - Mickey's Music Adventure Visualizer")
        self.geometry("1100x800")

        try:
            self.mod = _import_student_module()
        except Exception as e:
            messagebox.showerror("Import error", str(e))
            self.mod = None 

        self.case_numbers = _available_cases()
        self.grid_files = _available_grids()

        self._build_ui()
        
        # Auto-load the first testcase on startup if available
        if self.case_numbers:
            self._load_case_to_view()

    # -------------------------
    # UI construction
    # -------------------------

    def _build_ui(self) -> None:
        nb = ttk.Notebook(self)
        nb.pack(fill="both", expand=True)

        self.tab_play = ttk.Frame(nb)
        self.tab_cases = ttk.Frame(nb)

        nb.add(self.tab_play, text="Manual Testcases")
        nb.add(self.tab_cases, text="Given Testcases")

        self._build_playground_tab(self.tab_play)
        self._build_testcases_tab(self.tab_cases)

    def _build_playground_tab(self, parent: ttk.Frame) -> None:
        # --- Map Configuration Area (Top) ---
        map_frame = ttk.LabelFrame(parent, text="1. Map Configuration")
        map_frame.pack(fill="x", padx=12, pady=8)

        map_toolbar = ttk.Frame(map_frame)
        map_toolbar.pack(fill="x", padx=12, pady=4)
        
        ttk.Label(map_toolbar, text="Load from grids/ folder:").pack(side="left")
        
        self.grid_var = tk.StringVar()
        if self.grid_files:
            self.grid_var.set(self.grid_files[0])
        
        self.grid_combo = ttk.Combobox(map_toolbar, textvariable=self.grid_var, values=self.grid_files, state="readonly", width=15)
        self.grid_combo.pack(side="left", padx=8)
        
        ttk.Button(map_toolbar, text="Load Map", command=self._load_selected_map).pack(side="left")
        ttk.Label(map_toolbar, text=" (Or manually edit the JSON below)").pack(side="left", padx=10)

        self.pg_grid = tk.Text(map_frame, height=6, width=80)
        self.pg_grid.pack(anchor="w", fill="x", padx=12, pady=4)
        default_grid = "[\n  [0, 0, 1, 0, 3],\n  [0, 2, 1, 0, 0],\n  [0, 0, 0, 2, 0],\n  [1, 1, 0, 1, 1],\n  [3, 0, 2, 0, 0]\n]"
        self.pg_grid.insert("1.0", default_grid)

        # --- Task Testing Area (Bottom 2x3 Grid) ---
        tasks_frame = ttk.LabelFrame(parent, text="2. Task Testing")
        tasks_frame.pack(fill="both", expand=True, padx=12, pady=8)

        # Configure exactly 3 equal-width columns
        tasks_frame.columnconfigure(0, weight=1, uniform="col")
        tasks_frame.columnconfigure(1, weight=1, uniform="col")
        tasks_frame.columnconfigure(2, weight=1, uniform="col")
        
        tasks_frame.rowconfigure(0, weight=0) # Inputs
        tasks_frame.rowconfigure(1, weight=1) # Outputs

        # === COLUMN 0: Task 1 ===
        f_t1_in = ttk.LabelFrame(tasks_frame, text="Task 1: Input")
        f_t1_in.grid(row=0, column=0, sticky="nsew", padx=5, pady=5)
        
        ttk.Label(f_t1_in, text="Current Pos [row, col]:").pack(anchor="w", padx=8, pady=2)
        self.pg_t1_pos = ttk.Entry(f_t1_in)
        self.pg_t1_pos.pack(fill="x", padx=8, pady=2)
        self.pg_t1_pos.insert(0, "[0, 0]")

        ttk.Label(f_t1_in, text="Direction (N/S/E/W):").pack(anchor="w", padx=8, pady=2)
        self.pg_t1_dir = ttk.Entry(f_t1_in)
        self.pg_t1_dir.pack(fill="x", padx=8, pady=2)
        self.pg_t1_dir.insert(0, "\"S\"")

        ttk.Button(f_t1_in, text="Run Task 1", command=self._run_task1).pack(pady=8)

        f_t1_out = ttk.LabelFrame(tasks_frame, text="Task 1: Output")
        f_t1_out.grid(row=1, column=0, sticky="nsew", padx=5, pady=5)
        self.pg_t1_out = tk.Text(f_t1_out, height=3)
        self.pg_t1_out.pack(fill="both", expand=True, padx=8, pady=8)

        # === COLUMN 1: Task 2 ===
        f_t2_in = ttk.LabelFrame(tasks_frame, text="Task 2: Input")
        f_t2_in.grid(row=0, column=1, sticky="nsew", padx=5, pady=5)

        ttk.Label(f_t2_in, text="Current Pos [row, col]:").pack(anchor="w", padx=8, pady=2)
        self.pg_t2_pos = ttk.Entry(f_t2_in)
        self.pg_t2_pos.pack(fill="x", padx=8, pady=2)
        self.pg_t2_pos.insert(0, "[0, 0]")

        ttk.Button(f_t2_in, text="Run Task 2", command=self._run_task2).pack(pady=8)

        f_t2_out = ttk.LabelFrame(tasks_frame, text="Task 2: Output")
        f_t2_out.grid(row=1, column=1, sticky="nsew", padx=5, pady=5)
        self.pg_t2_out = tk.Text(f_t2_out, height=3)
        self.pg_t2_out.pack(fill="both", expand=True, padx=8, pady=8)

        # === COLUMN 2: Task 3 ===
        f_t3_in = ttk.LabelFrame(tasks_frame, text="Task 3: Input")
        f_t3_in.grid(row=0, column=2, sticky="nsew", padx=5, pady=5)

        ttk.Label(f_t3_in, text="Start Pos [row, col]:").pack(anchor="w", padx=8, pady=2)
        self.pg_t3_pos = ttk.Entry(f_t3_in)
        self.pg_t3_pos.pack(fill="x", padx=8, pady=2)
        self.pg_t3_pos.insert(0, "[0, 0]")

        ttk.Label(f_t3_in, text="Moves (JSON list of str):").pack(anchor="w", padx=8, pady=2)
        self.pg_t3_moves = ttk.Entry(f_t3_in)
        self.pg_t3_moves.pack(fill="x", padx=8, pady=2)
        self.pg_t3_moves.insert(0, "[\"S\", \"E\", \"S\", \"E\", \"E\", \"N\"]")

        ttk.Button(f_t3_in, text="Run Task 3", command=self._run_task3).pack(pady=8)

        f_t3_out = ttk.LabelFrame(tasks_frame, text="Task 3: Output")
        f_t3_out.grid(row=1, column=2, sticky="nsew", padx=5, pady=5)
        self.pg_t3_out = tk.Text(f_t3_out, height=6)
        self.pg_t3_out.pack(fill="both", expand=True, padx=8, pady=8)


    def _build_testcases_tab(self, parent: ttk.Frame) -> None:
        info = ttk.Label(
            parent,
            text=(
                "Loads testcase files from the configured folder and checks your outputs.\n"
                f"Folder: {TESTCASE_DIR}\n"
            ),
            justify="left",
        )
        info.pack(anchor="w", padx=12, pady=8)

        top = ttk.Frame(parent)
        top.pack(fill="x", padx=12, pady=4)

        ttk.Label(top, text="Case:").pack(side="left")
        self.case_var = tk.StringVar(value=(self.case_numbers[0] if self.case_numbers else "01"))
        self.case_combo = ttk.Combobox(top, textvariable=self.case_var, values=self.case_numbers, width=6, state="readonly")
        self.case_combo.pack(side="left", padx=8)
        
        # Bind the combobox selection event to auto-load the case
        self.case_combo.bind("<<ComboboxSelected>>", lambda event: self._load_case_to_view())

        # ttk.Button(top, text="Load", command=self._load_case_to_view).pack(side="left", padx=4)
        ttk.Button(top, text="Run Test", command=self._run_loaded_case).pack(side="left", padx=4)

        self.case_status = ttk.Label(top, text="", font=("Helvetica", 11, "bold"))
        self.case_status.pack(side="left", padx=12)

        split = ttk.PanedWindow(parent, orient="horizontal")
        split.pack(fill="both", expand=True, padx=12, pady=8)

        left = ttk.Frame(split)
        right = ttk.Frame(split)
        split.add(left, weight=1)
        split.add(right, weight=1)

        ttk.Label(left, text="inputN.txt").pack(anchor="w")
        self.input_view = tk.Text(left, height=25, width=50)
        self.input_view.pack(fill="both", expand=True)

        ttk.Label(right, text="outputN.txt (expected)").pack(anchor="w")
        self.output_view = tk.Text(right, height=25, width=50)
        self.output_view.pack(fill="both", expand=True)

        self.loaded_case_in = None
        self.loaded_case_out = None


    # -------------------------
    # Playground actions
    # -------------------------

    def _load_selected_map(self):
        grid_name = self.grid_var.get()
        if not grid_name:
            messagebox.showinfo("Load Map", "No map selected.")
            return
            
        path = _project_root() / "grids" / grid_name
        if not path.exists():
            messagebox.showerror("Error", f"Could not find map file: {path}")
            return
            
        try:
            data = _load_json_text(path)
            self.pg_grid.delete("1.0", "end")
            
            # Format nicely
            formatted_grid = _format_grid_compact(data)
            self.pg_grid.insert("1.0", formatted_grid)
        except Exception as e:
            messagebox.showerror("Load Error", str(e))

    def _get_pg_grid(self):
        return json.loads(self.pg_grid.get("1.0", "end").strip())

    def _run_task1(self):
        if not self.mod: return
        try:
            grid = self._get_pg_grid()
            pos = json.loads(self.pg_t1_pos.get().strip())
            direction = json.loads(self.pg_t1_dir.get().strip())
            res = self.mod.calculate_next_step(pos, direction, grid)
            
            self.pg_t1_out.delete("1.0", "end")
            self.pg_t1_out.insert("1.0", _pretty(res))
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def _run_task2(self):
        if not self.mod: return
        try:
            grid = self._get_pg_grid()
            pos = json.loads(self.pg_t2_pos.get().strip())
            res = self.mod.assess_tile(pos, grid)
            
            self.pg_t2_out.delete("1.0", "end")
            self.pg_t2_out.insert("1.0", str(res))
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def _run_task3(self):
        if not self.mod: return
        try:
            grid = self._get_pg_grid()
            start_pos = json.loads(self.pg_t3_pos.get().strip())
            moves = json.loads(self.pg_t3_moves.get().strip())
            report = self.mod.simulate_path(start_pos, moves, grid)
            
            self.pg_t3_out.delete("1.0", "end")
            self.pg_t3_out.insert("1.0", "\n".join(str(line) for line in report))
        except Exception as e:
            messagebox.showerror("Error", str(e))


    # -------------------------
    # Testcase actions
    # -------------------------

    def _load_case_to_view(self, event=None) -> None:
        case_no = self.case_var.get()
        in_path = _case_path(case_no, "input")
        out_path = _case_path(case_no, "output")

        try:
            case_in = _load_json_text(in_path)
            case_out = _load_json_text(out_path)
        except Exception as e:
            messagebox.showerror("Load error", str(e))
            return

        self.loaded_case_in = case_in
        self.loaded_case_out = case_out

        # Display raw json exactly as it is (without injecting the grid array)
        self.input_view.delete("1.0", "end")
        self.input_view.insert("1.0", _pretty(case_in))

        self.output_view.delete("1.0", "end")
        self.output_view.insert("1.0", _pretty(case_out))

        self.case_status.config(text=f"Loaded case {case_no}", foreground="black")

    def _run_loaded_case(self) -> None:
        if self.mod is None:
            messagebox.showerror("Error", "Module is not imported.")
            return

        if self.loaded_case_in is None or self.loaded_case_out is None:
            messagebox.showinfo("Run", "Load a case first.")
            return

        case_no = self.case_var.get()
        mode = self.loaded_case_in.get("mode", "ALL")
        
        # Grid is dynamically fetched here so the student's code gets the full array
        grid = _fetch_grid(self.loaded_case_in)

        try:
            is_passed = False
            
            if mode == "TASK1":
                got = self.mod.calculate_next_step(self.loaded_case_in["current_pos"], self.loaded_case_in["direction"], grid)
                expected = self.loaded_case_out.get("expected_pos")
                is_passed = (got == expected)
                
            elif mode == "TASK2":
                got = self.mod.assess_tile(self.loaded_case_in["pos"], grid)
                expected = self.loaded_case_out.get("expected_status")
                is_passed = (got == expected)

            elif mode == "TASK3" or mode == "ALL":
                got = self.mod.simulate_path(self.loaded_case_in["start_pos"], self.loaded_case_in["moves"], grid)
                expected = self.loaded_case_out.get("expected_report")
                is_passed = (got == expected)

            if is_passed:
                self.case_status.config(text=f"Case {case_no}: PASS", foreground="green")
            else:
                self.case_status.config(text=f"Case {case_no}: FAIL (See console for details)", foreground="red")
                print(f"--- Case {case_no} FAILED ---")
                print(f"Expected: {expected}")
                print(f"Got     : {got}")

        except Exception as e:
            messagebox.showerror("Run error", str(e))
            self.case_status.config(text=f"Case {case_no}: ERROR", foreground="red")


if __name__ == "__main__":
    app = Lab7App()
    app.mainloop()
