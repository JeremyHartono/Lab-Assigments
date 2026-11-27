"""Tkinter workbench for the required and optional Lab 6 tasks."""

from __future__ import annotations

import ast
import importlib
import json
import struct
import tkinter as tk
from pathlib import Path
from tkinter import messagebox, ttk

ALGORITHMS = (
    "Run-length",
    "Coordinate",
    "List smoothing",
    "Lossy compression",
)
OPERATIONS = ("Encode", "Decode")
PREVIEW_ITEMS = 32
FILE_MAGIC = b"LAB6C1\n"

# Root folder holding the case folders offered in the "Run testcases" tab.
TESTCASE_ROOT = Path(__file__).resolve().parents[1] / "testcases"
# Folder whose files fill the file compress/decompress dropdowns.
FILE_TESTS_DIR = Path(__file__).resolve().parents[1] / "file_tests"
# Case folder names for the dropdown; folders that do not exist are skipped.
CASE_FOLDERS = ("public", "hidden")
# (first case number, last case number, function name) for each case block.
FUNCTION_RANGES = [
    (1, 5, "run_length_encoding"),
    (6, 10, "run_length_decoding"),
    (11, 15, "coordinate_encoding"),
    (16, 20, "coordinate_decoding"),
    (21, 25, "list_smoothing"),
    (26, 30, "lossy_compression"),
]

BONUS_LABEL = "(bonus task)"
# Optional functions and the algorithms that rely on them.
BONUS_FUNCTIONS = ("list_smoothing", "lossy_compression")
BONUS_ALGORITHMS = ("List smoothing", "Lossy compression")


def bonus_label(name, bonus_names):
    """Append the bonus label to ``name`` when it is a bonus task."""
    return f"{name} {BONUS_LABEL}" if name in bonus_names else name


def strip_bonus_label(label):
    """Return the plain algorithm name for a dropdown label."""
    return label.removesuffix(f" {BONUS_LABEL}")


# Dropdown labels for ALGORITHMS; strip_bonus_label() maps them back.
ALGORITHM_LABELS = tuple(bonus_label(name, BONUS_ALGORITHMS) for name in ALGORITHMS)


class Lab6App:
    """A small interface for list transformations and file processing."""

    def __init__(self, root):
        self.root = root
        self.root.title("Lab 6 - List Compression")
        self.root.geometry("920x680")
        self.root.minsize(720, 520)

        self.algorithm = tk.StringVar(value="Run-length")
        self.operation = tk.StringVar(value="Encode")
        self.tolerance = tk.StringVar(value="2")
        self.testcase_folder = tk.StringVar()
        self.testcase_case = tk.StringVar()
        self.testcase_expected = None
        self.testcase_numbers = {}
        self.file_compress_algorithm = tk.StringVar(value="Run-length")
        self.file_tolerance = tk.StringVar(value="2")
        self.compress_file_name = tk.StringVar()
        self.compress_file_path = tk.StringVar(value="No file selected")
        self.compress_file_status = tk.StringVar(value="Choose a file to begin.")
        self.compress_file_stats = tk.StringVar(value="")
        self.decompress_file_name = tk.StringVar()
        self.decompress_file_path = tk.StringVar(value="No file selected")
        self.decompress_file_status = tk.StringVar(
            value="Choose a .compressed file to begin.",
        )
        self.decompress_file_stats = tk.StringVar(value="")

        self.algorithm.trace_add("write", self._on_selection_changed)
        self.operation.trace_add("write", self._on_selection_changed)

        self._build_widgets()

    def _build_widgets(self):
        """Build the testcase, direct-array, compression, and decompression tabs."""
        main = ttk.Frame(self.root, padding=16)
        main.grid(row=0, column=0, sticky="nsew")
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main.columnconfigure(0, weight=1)
        main.rowconfigure(1, weight=1)

        ttk.Label(
            main,
            text="Lab 6: List Compression",
            font=("TkDefaultFont", 16, "bold"),
        ).grid(row=0, column=0, sticky="w", pady=(0, 10))

        notebook = ttk.Notebook(main)
        notebook.grid(row=1, column=0, sticky="nsew")

        self.testcase_tab = ttk.Frame(notebook, padding=12)
        self.array_tab = ttk.Frame(notebook, padding=12)
        self.file_compress_tab = ttk.Frame(notebook, padding=12)
        self.file_decompress_tab = ttk.Frame(notebook, padding=12)
        notebook.add(self.testcase_tab, text="Run testcases")
        notebook.add(self.array_tab, text="Direct arrays")
        notebook.add(self.file_compress_tab, text="Files compress")
        notebook.add(self.file_decompress_tab, text="Files decompress")
        notebook.bind("<<NotebookTabChanged>>", self._refresh_file_choices)

        self._build_testcase_tab()
        self._build_array_tab()
        self._build_file_compress_tab()
        self._build_file_decompress_tab()

    def _build_array_tab(self):
        """Build the direct-array workflow."""
        tab = self.array_tab
        tab.columnconfigure(0, weight=1)
        tab.rowconfigure(3, weight=1)
        tab.rowconfigure(6, weight=1)

        ttk.Label(
            tab,
            text="Enter a Python list, choose a task, and inspect the result.",
        ).grid(row=0, column=0, sticky="w", pady=(0, 10))

        controls = ttk.LabelFrame(tab, text="Experiment", padding=8)
        controls.grid(row=1, column=0, sticky="ew", pady=(0, 12))
        controls.columnconfigure(1, weight=1)
        controls.columnconfigure(3, weight=1)

        ttk.Label(controls, text="Task").grid(row=0, column=0, padx=6, pady=6)
        task_box = ttk.Combobox(
            controls,
            textvariable=self.algorithm,
            values=ALGORITHM_LABELS,
            state="readonly",
            width=28,
        )
        task_box.grid(row=0, column=1, padx=6, pady=6, sticky="ew")
        task_box.bind("<<ComboboxSelected>>", self._update_control_state)

        ttk.Label(controls, text="Operation").grid(row=0, column=2, padx=6, pady=6)
        operation_box = ttk.Combobox(
            controls,
            textvariable=self.operation,
            values=OPERATIONS,
            state="readonly",
            width=12,
        )
        operation_box.grid(row=0, column=3, padx=6, pady=6, sticky="ew")
        operation_box.bind("<<ComboboxSelected>>", self._update_control_state)

        self.tolerance_label = ttk.Label(controls, text="Tolerance")
        self.tolerance_entry = ttk.Entry(
            controls,
            textvariable=self.tolerance,
            width=10,
        )

        ttk.Label(tab, text="Input list (Python syntax)").grid(
            row=2,
            column=0,
            sticky="nw",
        )
        self.input_text = tk.Text(tab, height=7, wrap="none")
        self.input_text.grid(row=3, column=0, sticky="nsew", pady=(4, 12))
        self.input_text.insert(
            "1.0",
            "[]",
        )

        buttons = ttk.Frame(tab)
        buttons.grid(row=4, column=0, sticky="nw", pady=(0, 8))
        ttk.Button(buttons, text="Run", command=self.run_operation).grid(
            row=0,
            column=0,
            padx=(0, 8),
        )
        ttk.Button(buttons, text="Clear", command=self.clear).grid(row=0, column=1)

        ttk.Label(tab, text="Output").grid(row=5, column=0, sticky="nw")
        self.output_text = tk.Text(tab, height=8, wrap="none", state="disabled")
        self.output_text.grid(row=6, column=0, sticky="nsew", pady=(4, 0))
        self._update_control_state()

    def _build_testcase_tab(self):
        """Build the test-case workflow."""
        tab = self.testcase_tab
        tab.columnconfigure(0, weight=1)
        tab.rowconfigure(3, weight=1)
        tab.rowconfigure(6, weight=1)

        ttk.Label(
            tab,
            text="Pick a test case, inspect its input, and check the result.",
        ).grid(row=0, column=0, sticky="w", pady=(0, 10))

        controls = ttk.LabelFrame(tab, text="Test case", padding=8)
        controls.grid(row=1, column=0, sticky="ew", pady=(0, 12))
        controls.columnconfigure(1, weight=1)

        folders = self._available_case_folders()
        case_row = 0
        if folders:
            ttk.Label(controls, text="Folder").grid(
                row=0,
                column=0,
                padx=6,
                pady=6,
            )
            folder_box = ttk.Combobox(
                controls,
                textvariable=self.testcase_folder,
                values=folders,
                state="readonly",
                width=12,
            )
            folder_box.grid(row=0, column=1, padx=6, pady=6, sticky="ew")
            folder_box.bind("<<ComboboxSelected>>", self._on_case_folder_changed)
            self.testcase_folder.set(folders[0])
            case_row = 1

        ttk.Label(controls, text="Case").grid(
            row=case_row,
            column=0,
            padx=6,
            pady=6,
        )
        self.testcase_case_box = ttk.Combobox(
            controls,
            textvariable=self.testcase_case,
            values=self._testcase_labels(),
            state="readonly",
            width=12,
        )
        self.testcase_case_box.grid(
            row=case_row,
            column=1,
            padx=6,
            pady=6,
            sticky="ew",
        )
        self.testcase_case_box.bind(
            "<<ComboboxSelected>>",
            self._on_testcase_selected,
        )

        ttk.Label(tab, text="Input list (Python syntax)").grid(
            row=2,
            column=0,
            sticky="nw",
        )
        self.testcase_input_text = tk.Text(tab, height=7, wrap="none")
        self.testcase_input_text.grid(row=3, column=0, sticky="nsew", pady=(4, 12))

        buttons = ttk.Frame(tab)
        buttons.grid(row=4, column=0, sticky="nw", pady=(0, 8))
        ttk.Button(buttons, text="Run", command=self.run_testcase).grid(
            row=0,
            column=0,
            padx=(0, 8),
        )
        ttk.Button(buttons, text="Clear", command=self.clear_testcase).grid(
            row=0,
            column=1,
        )

        ttk.Label(tab, text="Output").grid(row=5, column=0, sticky="nw")
        self.testcase_output_text = tk.Text(
            tab,
            height=8,
            wrap="none",
            state="disabled",
        )
        self.testcase_output_text.grid(row=6, column=0, sticky="nsew", pady=(4, 0))
        labels = list(self.testcase_numbers)
        if labels:
            self.testcase_case.set(labels[0])
            self._on_testcase_selected()

    @staticmethod
    def _available_case_folders():
        """Return case folder names that exist under ``TESTCASE_ROOT``."""
        return [name for name in CASE_FOLDERS if (TESTCASE_ROOT / name).is_dir()]

    def _case_dir(self):
        """Return the folder for the currently selected case set."""
        name = self.testcase_folder.get()
        if name not in CASE_FOLDERS:
            name = CASE_FOLDERS[0]
        return TESTCASE_ROOT / name

    def _on_case_folder_changed(self, _event=None):
        """Rebuild the case dropdown for the newly selected folder."""
        self.testcase_numbers = {}
        self.testcase_expected = None
        self.testcase_case_box.configure(values=self._testcase_labels())
        labels = list(self.testcase_numbers)
        if labels:
            self.testcase_case.set(labels[0])
            self._on_testcase_selected()
            return
        self.testcase_case.set("")
        self.testcase_input_text.delete("1.0", "end")
        self._set_testcase_output("")

    def _testcase_labels(self):
        """Return dropdown labels for every case in the selected folder."""
        labels = []
        for number in self._discover_testcases():
            label = f"Case {number}"
            if self._function_for_case(number) in BONUS_FUNCTIONS:
                label = f"{label} {BONUS_LABEL}"
            self.testcase_numbers[label] = number
            labels.append(label)
        return labels

    def _discover_testcases(self):
        """Return sorted case numbers found in the selected case folder."""
        case_dir = self._case_dir()
        if not case_dir.is_dir():
            return []
        numbers = []
        for path in case_dir.glob("input*.txt"):
            digits = path.stem.removeprefix("input")
            if digits.isdigit():
                numbers.append(int(digits))
        return sorted(numbers)

    @staticmethod
    def _function_for_case(number):
        """Return the student function mapped to a case number."""
        for first, last, name in FUNCTION_RANGES:
            if first <= number <= last:
                return name
        return None

    def _on_testcase_selected(self, _event=None):
        """Load the selected case input and expected output."""
        number = self.testcase_numbers.get(self.testcase_case.get())
        if number is None:
            return
        case_dir = self._case_dir()
        try:
            text = (case_dir / f"input{number}.txt").read_text().strip()
        except OSError as error:
            messagebox.showerror(
                "Test case error",
                f"Could not read test case {number}: {error}",
            )
            return
        self.testcase_input_text.delete("1.0", "end")
        self.testcase_input_text.insert("1.0", text)
        self.testcase_expected = None
        try:
            expected_text = (case_dir / f"output{number}.txt").read_text().strip()
            self.testcase_expected = ast.literal_eval(expected_text)
        except (OSError, SyntaxError, ValueError):
            self.testcase_expected = None
        self._set_testcase_output("")

    def _parse_testcase_input(self):
        """Parse the testcase input text into positional/keyword arguments."""
        text = self.testcase_input_text.get("1.0", "end").strip()
        if not text:
            raise ValueError("input cannot be empty")
        try:
            value = ast.literal_eval(text)
        except (SyntaxError, ValueError):
            return self._split_testcase_call(text)
        if isinstance(value, tuple):
            return tuple(value), {}
        return (value,), {}

    @staticmethod
    def _split_testcase_call(text):
        """Split ``args..., name=value`` on top-level commas."""
        parts = []
        current = ""
        depth = 0
        quote = ""
        for char in text:
            if quote:
                current += char
                if char == quote:
                    quote = ""
            elif char in "\"'":
                quote = char
                current += char
            elif char in "([{":
                depth += 1
                current += char
            elif char in ")]}":
                depth -= 1
                current += char
            elif char == "," and depth == 0:
                parts.append(current.strip())
                current = ""
            else:
                current += char
        if current.strip():
            parts.append(current.strip())

        args = []
        kwargs = {}
        for part in parts:
            name, equals, value = part.partition("=")
            if equals and name.isidentifier():
                kwargs[name] = ast.literal_eval(value)
            else:
                args.append(ast.literal_eval(part))
        return tuple(args), kwargs

    def _run_testcase(self, tasks, number):
        """Call the function hard-coded for a case with its parsed input."""
        function_name = self._function_for_case(number)
        if function_name is None:
            raise ValueError(f"no function is mapped to test case {number}")
        args, kwargs = self._parse_testcase_input()
        return getattr(tasks, function_name)(*args, **kwargs)

    def run_testcase(self):
        """Run the selected test case and compare with its expected output."""
        try:
            tasks = self._load_tasks()
            number = self.testcase_numbers.get(self.testcase_case.get())
            if number is None:
                raise ValueError("choose a test case first")
            result = self._run_testcase(tasks, number)
            function_name = self._function_for_case(number)
            lines = [
                f"Function: {bonus_label(function_name, BONUS_FUNCTIONS)}",
                f"Result:   {result!r}",
            ]
            if self.testcase_expected is not None:
                lines.append(f"Expected: {self.testcase_expected!r}")
                passed = result == self.testcase_expected
                lines.append("pass" if passed else "not pass")
            self._set_testcase_output("\n".join(lines))
        except Exception as error:
            messagebox.showerror("Input or algorithm error", str(error))

    def clear_testcase(self):
        """Clear testcase input and output."""
        self.testcase_input_text.delete("1.0", "end")
        self._set_testcase_output("")

    def _set_testcase_output(self, text):
        """Replace the read-only testcase output."""
        self.testcase_output_text.configure(state="normal")
        self.testcase_output_text.delete("1.0", "end")
        self.testcase_output_text.insert("1.0", text)
        self.testcase_output_text.configure(state="disabled")

    def _build_file_compress_tab(self):
        """Build the file compression workflow."""
        tab = self.file_compress_tab
        tab.columnconfigure(0, weight=1)
        tab.rowconfigure(3, weight=1)
        tab.rowconfigure(5, weight=1)

        intro = ttk.Frame(tab)
        intro.grid(row=0, column=0, sticky="ew", pady=(0, 10))
        intro.columnconfigure(1, weight=1)
        ttk.Label(intro, text="File").grid(row=0, column=0, padx=(0, 8))
        self.compress_file_box = ttk.Combobox(
            intro,
            textvariable=self.compress_file_name,
            values=self._compress_file_choices(),
            state="readonly",
        )
        self.compress_file_box.grid(row=0, column=1, sticky="ew")
        self.compress_file_box.bind(
            "<<ComboboxSelected>>",
            self._on_compress_file_selected,
        )

        settings = ttk.Frame(tab)
        settings.grid(row=1, column=0, sticky="w", pady=(0, 10))
        ttk.Label(settings, text="Mode").grid(row=0, column=0, padx=(0, 6))
        mode_box = ttk.Combobox(
            settings,
            textvariable=self.file_compress_algorithm,
            values=ALGORITHM_LABELS,
            state="readonly",
            width=28,
        )
        mode_box.grid(row=0, column=1, padx=(0, 12))
        mode_box.bind("<<ComboboxSelected>>", self._update_compress_control_state)

        self.file_tolerance_label = ttk.Label(settings, text="Tolerance")
        self.file_tolerance_entry = ttk.Entry(
            settings,
            textvariable=self.file_tolerance,
            width=8,
        )
        self.file_tolerance_label.grid(row=0, column=2, padx=(0, 6))
        self.file_tolerance_entry.grid(row=0, column=3, padx=(0, 12))
        ttk.Button(
            settings,
            text="Compress file",
            command=self.compress_file,
        ).grid(row=0, column=4)

        ttk.Label(tab, textvariable=self.compress_file_status).grid(
            row=2,
            column=0,
            sticky="w",
            pady=(0, 8),
        )
        previews = self._build_file_previews(
            tab,
            "Original bytes (first 32)",
            "Encoded result (first 32)",
        )
        self.compress_original_preview, self.compress_result_preview = previews

        ttk.Label(tab, text="File information").grid(
            row=4,
            column=0,
            sticky="w",
        )
        ttk.Label(
            tab,
            textvariable=self.compress_file_stats,
            justify="left",
            anchor="w",
        ).grid(row=5, column=0, sticky="nw", pady=(4, 0))
        self._update_compress_control_state()

    def _build_file_decompress_tab(self):
        """Build the .compressed-file decompression workflow."""
        tab = self.file_decompress_tab
        tab.columnconfigure(0, weight=1)
        tab.rowconfigure(3, weight=1)
        tab.rowconfigure(5, weight=1)

        intro = ttk.Frame(tab)
        intro.grid(row=0, column=0, sticky="ew", pady=(0, 10))
        intro.columnconfigure(1, weight=1)
        ttk.Label(intro, text="Compressed file").grid(
            row=0,
            column=0,
            padx=(0, 8),
        )
        self.decompress_file_box = ttk.Combobox(
            intro,
            textvariable=self.decompress_file_name,
            values=self._decompress_file_choices(),
            state="readonly",
        )
        self.decompress_file_box.grid(row=0, column=1, sticky="ew")
        self.decompress_file_box.bind(
            "<<ComboboxSelected>>",
            self._on_decompress_file_selected,
        )

        ttk.Button(
            tab,
            text="Decompress file",
            command=self.decompress_file,
        ).grid(row=1, column=0, sticky="w", pady=(0, 10))
        ttk.Label(tab, textvariable=self.decompress_file_status).grid(
            row=2,
            column=0,
            sticky="w",
            pady=(0, 8),
        )
        previews = self._build_file_previews(
            tab,
            "Compressed bytes (first 32)",
            "Decompressed bytes (first 32)",
        )
        self.decompress_input_preview, self.decompress_result_preview = previews

        ttk.Label(tab, text="File information").grid(
            row=4,
            column=0,
            sticky="w",
        )
        ttk.Label(
            tab,
            textvariable=self.decompress_file_stats,
            justify="left",
            anchor="w",
        ).grid(row=5, column=0, sticky="nw", pady=(4, 0))

    @staticmethod
    def _build_file_previews(tab, left_title, right_title):
        """Create two side-by-side text areas and return them."""
        previews = ttk.Frame(tab)
        previews.grid(row=3, column=0, sticky="nsew", pady=(0, 12))
        previews.columnconfigure(0, weight=1)
        previews.columnconfigure(1, weight=1)
        previews.rowconfigure(1, weight=1)

        ttk.Label(previews, text=left_title).grid(
            row=0,
            column=0,
            sticky="w",
            padx=(0, 8),
        )
        ttk.Label(previews, text=right_title).grid(
            row=0,
            column=1,
            sticky="w",
            padx=(8, 0),
        )
        left = tk.Text(previews, height=10, wrap="word", state="disabled")
        left.grid(row=1, column=0, sticky="nsew", padx=(0, 8))
        right = tk.Text(previews, height=10, wrap="word", state="disabled")
        right.grid(row=1, column=1, sticky="nsew", padx=(8, 0))
        return left, right

    def _update_control_state(self, _event=None):
        """Show tolerance only for the bonus tasks."""
        bonus_task = self._selected_algorithm() in BONUS_ALGORITHMS
        self._set_entry_state(self.tolerance_entry, bonus_task)
        self.tolerance_label.configure(
            state="normal" if bonus_task else "disabled",
        )
        if bonus_task:
            self.tolerance_label.grid(
                row=1,
                column=0,
                padx=6,
                pady=6,
            )
            self.tolerance_entry.grid(
                row=1,
                column=1,
                padx=6,
                pady=6,
                sticky="w",
            )
        else:
            self.tolerance_label.grid_remove()
            self.tolerance_entry.grid_remove()

        if bonus_task:
            self.operation.set("Encode")

    def _selected_algorithm(self):
        """Return the direct-array algorithm without its bonus label."""
        return strip_bonus_label(self.algorithm.get())

    def _selected_file_algorithm(self):
        """Return the file compression mode without its bonus label."""
        return strip_bonus_label(self.file_compress_algorithm.get())

    def _update_compress_control_state(self, _event=None):
        """Show file tolerance only for the bonus compression modes."""
        if self._selected_file_algorithm() in BONUS_ALGORITHMS:
            self.file_tolerance_label.grid()
            self.file_tolerance_entry.grid()
        else:
            self.file_tolerance_label.grid_remove()
            self.file_tolerance_entry.grid_remove()

    def _on_selection_changed(self, *_args):
        """Keep dependent controls synchronized with selections."""
        if hasattr(self, "tolerance_entry"):
            self._update_control_state()

    @staticmethod
    def _set_entry_state(entry, enabled):
        entry.configure(state="normal" if enabled else "disabled")

    def _load_tasks(self):
        """Reload and return the current student task module."""
        importlib.invalidate_caches()
        if __package__ and "." in __package__:
            package = __package__.split(".")[0]
            candidates = [f"{package}.lab6", f"{package}.solution"]
        else:
            candidates = ["lab6", "solution"]
        for module_name in candidates:
            try:
                module = importlib.import_module(module_name)
            except ModuleNotFoundError:
                continue
            return importlib.reload(module)
        raise ModuleNotFoundError(
            "lab6.py or solution.py not found on sys.path",
        )

    def _parse_input(self):
        """Parse the direct-array text as a Python list or tuple."""
        text = self.input_text.get("1.0", "end").strip()
        if not text:
            raise ValueError("input cannot be empty")
        try:
            value = ast.literal_eval(text)
        except (SyntaxError, ValueError) as error:
            raise ValueError(f"input syntax error: {error}") from error
        if not isinstance(value, (list, tuple)):
            raise ValueError("input must be a Python list or tuple")
        return list(value)

    def _read_tolerance(self, variable=None):
        """Read a tolerance field."""
        source = variable or self.tolerance
        try:
            return int(source.get().strip())
        except ValueError as error:
            raise ValueError("tolerance must be an integer") from error

    def run_operation(self):
        """Run the selected direct-array function."""
        try:
            tasks = self._load_tasks()
            value = self._parse_input()
            result = self._run_selected_task(tasks, value)
            self._set_output(repr(result))
        except Exception as error:
            messagebox.showerror("Input or algorithm error", str(error))

    def _run_selected_task(self, tasks, value):
        """Dispatch the direct-array selection to one student function."""
        task_names = {
            ("Run-length", "Encode"): "run_length_encoding",
            ("Run-length", "Decode"): "run_length_decoding",
            ("Coordinate", "Encode"): "coordinate_encoding",
            ("List smoothing", "Encode"): "list_smoothing",
            ("Lossy compression", "Encode"): "lossy_compression",
        }
        algorithm = self._selected_algorithm()
        name = task_names.get((algorithm, self.operation.get()))
        if name in BONUS_FUNCTIONS:
            return getattr(tasks, name)(value, self._read_tolerance())
        if name is not None:
            return getattr(tasks, name)(value)

        if algorithm == "Coordinate" and self.operation.get() == "Decode":
            if not isinstance(value, (list, tuple)) or len(value) != 2:
                raise ValueError(
                    "coordinate decoding input must be (encoded_list, original_length)"
                )
            encoded_list, length = value
            return tasks.coordinate_decoding(encoded_list, int(length))

        raise ValueError("choose a supported task and operation")

    def _set_output(self, text):
        """Replace the read-only direct-array output."""
        self.output_text.configure(state="normal")
        self.output_text.delete("1.0", "end")
        self.output_text.insert("1.0", text)
        self.output_text.configure(state="disabled")

    def clear(self):
        """Clear direct-array input and output."""
        self.input_text.delete("1.0", "end")
        self._set_output("")

    def _on_compress_file_selected(self, _event=None):
        """Load the selected file and preview its bytes."""
        name = self.compress_file_name.get()
        if not name:
            return
        path = FILE_TESTS_DIR / name
        self.compress_file_path.set(str(path))
        try:
            data = path.read_bytes()
        except OSError as error:
            self.compress_file_status.set(f"Could not read file: {error}")
            return
        self._set_file_text(
            self.compress_original_preview,
            repr(list(data[:PREVIEW_ITEMS])),
        )
        self._set_file_text(self.compress_result_preview, "")
        self.compress_file_stats.set(f"Input size: {len(data):,} bytes")
        self.compress_file_status.set(
            "File selected. Choose a mode and compress it.",
        )

    def _on_decompress_file_selected(self, _event=None):
        """Load the selected ``.compressed`` file and preview its bytes."""
        name = self.decompress_file_name.get()
        if not name:
            return
        path = FILE_TESTS_DIR / name
        self.decompress_file_path.set(str(path))
        try:
            data = path.read_bytes()
        except OSError as error:
            self.decompress_file_status.set(f"Could not read file: {error}")
            return
        self._set_file_text(
            self.decompress_input_preview,
            repr(list(data[:PREVIEW_ITEMS])),
        )
        self._set_file_text(self.decompress_result_preview, "")
        self.decompress_file_stats.set(f"Input size: {len(data):,} bytes")
        self.decompress_file_status.set(
            "Compressed file selected. Click Decompress file.",
        )

    @staticmethod
    def _file_tests_names(suffixes):
        """Return sorted file names in ``FILE_TESTS_DIR``, filtered by suffixes."""
        if not FILE_TESTS_DIR.is_dir():
            return []
        names = [
            path.name for path in FILE_TESTS_DIR.iterdir() if path.is_file()
        ]
        if suffixes:
            names = [name for name in names if name.endswith(tuple(suffixes))]
        return sorted(names)

    @classmethod
    def _compress_file_choices(cls):
        """Return the file_tests files offered for compression."""
        return [
            name
            for name in cls._file_tests_names(())
            if not name.endswith((".compressed", ".decompressed"))
        ]

    @classmethod
    def _decompress_file_choices(cls):
        """Return the ``.compressed`` file_tests files offered for decoding."""
        return cls._file_tests_names((".compressed",))

    def _refresh_file_choices(self, _event=None):
        """Refresh both file dropdowns when the selected tab changes."""
        if hasattr(self, "compress_file_box"):
            self.compress_file_box.configure(values=self._compress_file_choices())
        if hasattr(self, "decompress_file_box"):
            self.decompress_file_box.configure(
                values=self._decompress_file_choices(),
            )

    def compress_file(self):
        """Compress the selected file and write ``<name>.compressed``."""
        selected = self.compress_file_path.get()
        if not selected or selected == "No file selected":
            messagebox.showerror("No file selected", "Choose a file first.")
            return

        path = Path(selected)
        try:
            data = path.read_bytes()
            tasks = self._load_tasks()
            result_preview, output_bytes, output_path = self._compress_file(
                tasks,
                path,
                data,
            )
        except Exception as error:
            messagebox.showerror("File compression error", str(error))
            return
        self._show_file_result(
            self.compress_original_preview,
            self.compress_result_preview,
            self.compress_file_stats,
            self.compress_file_status,
            data,
            output_bytes,
            result_preview,
            output_path,
            "Compression",
        )

    def decompress_file(self):
        """Decompress a selected ``.compressed`` file."""
        selected = self.decompress_file_path.get()
        if not selected or selected == "No file selected":
            messagebox.showerror(
                "No compressed file selected",
                "Choose a .compressed file first.",
            )
            return
        path = Path(selected)
        if path.suffix != ".compressed":
            messagebox.showerror(
                "Invalid file",
                "The decompression tab accepts only .compressed files.",
            )
            return

        try:
            data = path.read_bytes()
            tasks = self._load_tasks()
            result_preview, output_bytes, output_path = self._decompress_file(
                tasks,
                path,
                data,
            )
        except Exception as error:
            messagebox.showerror("File decompression error", str(error))
            return
        self._show_file_result(
            self.decompress_input_preview,
            self.decompress_result_preview,
            self.decompress_file_stats,
            self.decompress_file_status,
            data,
            output_bytes,
            result_preview,
            output_path,
            "Decompression",
        )

    def _show_file_result(
        self,
        input_widget,
        result_widget,
        stats_variable,
        status_variable,
        input_bytes,
        output_bytes,
        result_preview,
        output_path,
        action,
    ):
        """Update previews and size information after a file operation."""
        input_size = len(input_bytes)
        output_size = len(output_bytes)
        ratio = output_size / input_size if input_size else None
        ratio_text = "n/a (empty input)" if ratio is None else f"{ratio:.3f}"
        self._set_file_text(
            input_widget,
            repr(list(input_bytes[:PREVIEW_ITEMS])),
        )
        self._set_file_text(result_widget, repr(result_preview))
        if action == "Compression":
            saved_text = "n/a" if input_size == 0 else f"{(1 - ratio) * 100:.1f}%"
            stats_variable.set(
                f"Input size:  {input_size:,} bytes\n"
                f"Output size: {output_size:,} bytes\n"
                f"Compression ratio (output/input): {ratio_text}\n"
                f"Space saved: {saved_text}\n"
                f"Output file: {output_path}",
            )
        else:
            stats_variable.set(
                f"Compressed size:   {input_size:,} bytes\n"
                f"Decompressed size: {output_size:,} bytes\n"
                f"Expansion ratio (output/input): {ratio_text}\n"
                f"Output file: {output_path}",
            )
        status_variable.set(f"{action} complete.")

    def _compress_file(self, tasks, path, data):
        """Apply the selected encoder and write a self-describing container."""
        values = list(data)
        mode = self._selected_file_algorithm()
        tolerance = (
            self._read_tolerance(self.file_tolerance)
            if mode in BONUS_ALGORITHMS
            else 2
        )
        encoders = {
            "Run-length": tasks.run_length_encoding,
            "Coordinate": tasks.coordinate_encoding,
            "List smoothing": tasks.list_smoothing,
            "Lossy compression": tasks.lossy_compression,
        }
        encoder = encoders[mode]
        payload = (
            encoder(values, tolerance)
            if mode in BONUS_ALGORITHMS
            else encoder(values)
        )
        container = self._encode_container(
            mode,
            len(values),
            tolerance,
            payload,
        )
        output_path = Path(f"{path}.compressed")
        output_path.write_bytes(container)
        return payload[:PREVIEW_ITEMS], container, output_path

    def _decompress_file(self, tasks, path, data):
        """Read the compressed container and reconstruct its byte values."""
        mode, original_length, _tolerance, payload = self._decode_container(data)
        decoders = {
            "Run-length": tasks.run_length_decoding,
            "Coordinate": lambda value: tasks.coordinate_decoding(
                value,
                original_length,
            ),
            "List smoothing": lambda value: value,
            "Lossy compression": tasks.run_length_decoding,
        }
        values = decoders[mode](payload)
        output_bytes = bytes(int(value) % 256 for value in values)
        output_path = Path(f"{path}.decompressed")
        output_path.write_bytes(output_bytes)
        return values[:PREVIEW_ITEMS], output_bytes, output_path

    @staticmethod
    def _encode_container(mode, original_length, tolerance, payload):
        """Serialize mode metadata and list payload into bytes."""
        header = json.dumps(
            {
                "mode": mode,
                "length": original_length,
                "tolerance": tolerance,
            },
            separators=(",", ":"),
        ).encode("utf-8")
        body = json.dumps(payload, separators=(",", ":")).encode("utf-8")
        return FILE_MAGIC + struct.pack(">I", len(header)) + header + body

    @staticmethod
    def _decode_container(data):
        """Read the container created by ``_encode_container``."""
        header_start = len(FILE_MAGIC)
        header_size_end = header_start + 4
        if not data.startswith(FILE_MAGIC):
            raise ValueError("the selected file is not a Lab 6 compressed file")
        header_size = struct.unpack(
            ">I",
            data[header_start:header_size_end],
        )[0]
        header_end = header_size_end + header_size
        header = json.loads(data[header_size_end:header_end].decode("utf-8"))
        payload = json.loads(data[header_end:].decode("utf-8"))
        return (
            header["mode"],
            int(header["length"]),
            int(header["tolerance"]),
            Lab6App._restore_pairs(payload),
        )

    @staticmethod
    def _restore_pairs(payload):
        """Restore pair-shaped JSON items to tuples for decoder functions."""
        if isinstance(payload, list) and all(
            isinstance(item, list) and len(item) == 2 for item in payload
        ):
            return [tuple(item) for item in payload]
        return payload

    @staticmethod
    def _flatten_pairs(pairs):
        """Flatten pairs for small direct helper checks."""
        flattened = bytearray()
        for value, count in pairs:
            remaining = int(count)
            while remaining > 255:
                flattened.extend((int(value), 255))
                remaining -= 255
            flattened.extend((int(value), remaining))
        return bytes(flattened)

    @staticmethod
    def _set_file_text(widget, text):
        widget.configure(state="normal")
        widget.delete("1.0", "end")
        widget.insert("1.0", text)
        widget.configure(state="disabled")


def launch():
    """Create the Tk root window and start the event loop."""
    root = tk.Tk()
    Lab6App(root)
    root.mainloop()
