"""Simple CLI for Lab 6 test cases and bonus file compression."""

import ast
import importlib
import json
import struct
import sys
from pathlib import Path

TESTCASE_DIR = Path(__file__).resolve().parent

# Folder containing the input<n>.txt / output<n>.txt case files.
CASE_DIR = TESTCASE_DIR / "testcases" / "public"
# Folder containing lab6.py or solution.py.
SOLUTION_DIR = TESTCASE_DIR
# Folder holding the sample files used by the compress/decompress options.
FILE_TESTS_DIR = TESTCASE_DIR / "file_tests"

FILE_MAGIC = b"LAB6C1\n"
PREVIEW_ITEMS = 32

MODES = (
    "Run-length",
    "Coordinate",
    "List smoothing",
    "Lossy compression",
)

# (first case number, last case number, function name)
FUNCTION_RANGES = [
    (1, 5, "run_length_encoding"),
    (6, 10, "run_length_decoding"),
    (11, 15, "coordinate_encoding"),
    (16, 20, "coordinate_decoding"),
    (21, 25, "list_smoothing"),
    (26, 30, "lossy_compression"),
]

SOLUTION_FILE_NAMES = ("lab6.py", "solution.py")

TASK_FUNCTIONS = [name for _, _, name in FUNCTION_RANGES]

OPTIONAL_FUNCTIONS = ("list_smoothing", "lossy_compression")

# Compression modes that rely on the optional (bonus) functions.
OPTIONAL_MODES = ("List smoothing", "Lossy compression")

BONUS_LABEL = "(bonus task)"


def bonus_label(name, bonus_names):
    """Append the bonus label to ``name`` when it is a bonus task."""
    return f"{name} {BONUS_LABEL}" if name in bonus_names else name


def load_lab6(solution_dir):
    """Import ``lab6`` or ``solution`` from ``solution_dir``."""
    sys.path.insert(0, str(solution_dir))
    for stem in (name.removesuffix(".py") for name in SOLUTION_FILE_NAMES):
        if (Path(solution_dir) / f"{stem}.py").is_file():
            return importlib.import_module(stem)
    raise SystemExit(
        f"{' or '.join(SOLUTION_FILE_NAMES)} not found in: {solution_dir}",
    )


lab6 = load_lab6(SOLUTION_DIR)


def parse_input_file(input_path):
    """Parse an input file into positional and keyword arguments.

    Each non-empty line is one argument group, normally a Python literal:
    a tuple such as ``[], 0`` unpacks into several positional arguments, a
    dict such as ``{'tolerance': 1}`` supplies keyword arguments, and any
    other literal (usually a list) is sent as a single argument. Lines in
    keyword-call syntax such as ``[1], tolerance=2`` are also accepted.
    """
    args = ()
    kwargs = {}
    for line in input_path.read_text().splitlines():
        if not line.strip():
            continue
        line_args, line_kwargs = parse_argument_line(line.strip())
        args = args + line_args
        kwargs.update(line_kwargs)
    return args, kwargs


def parse_argument_line(line):
    """Parse one line of arguments, accepting both supported formats."""
    try:
        parsed = ast.literal_eval(line)
    except (SyntaxError, ValueError):
        return split_call_syntax(line)
    if isinstance(parsed, tuple):
        return tuple(parsed), {}
    if isinstance(parsed, dict):
        return (), parsed
    return (parsed,), {}


def split_call_syntax(line):
    """Split ``args..., name=value`` on top-level commas."""
    parts = []
    current = ""
    depth = 0
    quote = ""
    for char in line:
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


def find_case_files(number):
    input_path = CASE_DIR / f"input{number}.txt"
    output_path = CASE_DIR / f"output{number}.txt"
    if input_path.exists() and output_path.exists():
        return input_path, output_path
    return None, None


def function_for_case(number):
    for first, last, name in FUNCTION_RANGES:
        if first <= number <= last:
            return name
    return None


def run_case(number):
    input_path, output_path = find_case_files(number)
    if input_path is None:
        print(f"No test case {number} found.")
        return False

    function_name = function_for_case(number)
    if function_name is None:
        print(f"No function is mapped to test case {number}.")
        return False

    args, kwargs = parse_input_file(input_path)
    expected = ast.literal_eval(output_path.read_text().strip())

    try:
        result = getattr(lab6, function_name)(*args, **kwargs)
    except Exception as error:
        print("not pass")
        print(f"  function:        {bonus_label(function_name, OPTIONAL_FUNCTIONS)}")
        print(f"  error:           {type(error).__name__}: {error}")
        print(f"  expected output: {expected!r}")
        return False

    if result == expected:
        print("pass")
        return True

    print("not pass")
    print(f"  function:        {bonus_label(function_name, OPTIONAL_FUNCTIONS)}")
    print(f"  student output:  {result!r}")
    print(f"  expected output: {expected!r}")
    return False


def choose_function():
    """Ask which task function to run."""
    print("Choose a function:")
    for index, name in enumerate(TASK_FUNCTIONS, start=1):
        print(f"  {index}) {bonus_label(name, OPTIONAL_FUNCTIONS)}")
    line = input(f"Function (1-{len(TASK_FUNCTIONS)}): ").strip()
    if not line.isdigit() or not 1 <= int(line) <= len(TASK_FUNCTIONS):
        raise ValueError("please choose a function number from the list")
    return TASK_FUNCTIONS[int(line) - 1]


def try_function_flow():
    """Run a task function on an input the user types in."""
    function_name = choose_function()
    line = input(
        "Enter your input (e.g. [4, 4, 4, 2, 2], or [(2, 5), (4, 3)], 5, "
        "or [10, 11, 40], tolerance=2): ",
    ).strip()
    if not line:
        raise ValueError("no input entered")
    args, kwargs = parse_argument_line(line)
    try:
        result = getattr(lab6, function_name)(*args, **kwargs)
    except Exception as error:
        raise ValueError(
            f"{function_name} failed: {type(error).__name__}: {error}",
        ) from None
    print(f"Result: {result!r}")


def read_path(prompt):
    """Ask for a file name inside ``FILE_TESTS_DIR`` and return its path."""
    if FILE_TESTS_DIR.is_dir():
        print(f"Files in {FILE_TESTS_DIR.name}:")
        for entry in sorted(FILE_TESTS_DIR.iterdir()):
            if entry.is_file():
                print(f"  {entry.name}")
    line = input(prompt).strip()
    if not line:
        raise ValueError("no file name entered")
    path = FILE_TESTS_DIR / line
    if not path.exists():
        raise ValueError(f"file not found: {path}")
    return path


def choose_mode():
    """Ask which compression mode to use."""
    print("Choose a compression mode:")
    for index, mode in enumerate(MODES, start=1):
        print(f"  {index}) {bonus_label(mode, OPTIONAL_MODES)}")
    line = input(f"Mode (1-{len(MODES)}): ").strip()
    if not line.isdigit() or not 1 <= int(line) <= len(MODES):
        raise ValueError("please choose a mode number from the list")
    return MODES[int(line) - 1]


def read_tolerance():
    """Ask for the tolerance used by the bonus tasks."""
    line = input("Enter a tolerance (e.g. 2): ").strip()
    try:
        return int(line)
    except ValueError:
        raise ValueError("tolerance must be an integer") from None


def compress_flow():
    """Compress a file and write ``<name>.compressed`` beside it."""
    path = read_path(
        "File to compress (e.g. repeated_text (Run-length).txt): ",
    )
    mode = choose_mode()
    tolerance = read_tolerance() if mode in OPTIONAL_MODES else 2

    data = path.read_bytes()
    values = list(data)
    encoders = {
        "Run-length": lab6.run_length_encoding,
        "Coordinate": lab6.coordinate_encoding,
        "List smoothing": lab6.list_smoothing,
        "Lossy compression": lab6.lossy_compression,
    }
    encoder = encoders[mode]
    payload = (
        encoder(values, tolerance)
        if mode in OPTIONAL_MODES
        else encoder(values)
    )

    container = encode_container(mode, len(values), tolerance, payload)
    output_path = Path(f"{path}.compressed")
    output_path.write_bytes(container)

    print(f"Original bytes (first {PREVIEW_ITEMS}): {list(data[:PREVIEW_ITEMS])!r}")
    print(f"Encoded result (first {PREVIEW_ITEMS}): {payload[:PREVIEW_ITEMS]!r}")
    input_size = len(data)
    output_size = len(container)
    ratio = output_size / input_size if input_size else None
    ratio_text = "n/a (empty input)" if ratio is None else f"{ratio:.3f}"
    saved_text = "n/a" if input_size == 0 else f"{(1 - ratio) * 100:.1f}%"
    print(
        f"Input size:  {input_size:,} bytes\n"
        f"Output size: {output_size:,} bytes\n"
        f"Compression ratio (output/input): {ratio_text}\n"
        f"Space saved: {saved_text}\n"
        f"Output file: {output_path}"
    )


def decompress_flow():
    """Decompress a ``.compressed`` file and write ``<name>.decompressed``."""
    path = read_path(
        "File to decompress (e.g. repeated_text (Run-length).txt.compressed): ",
    )
    if path.suffix != ".compressed":
        raise ValueError(
            "please choose a file whose name ends with .compressed",
        )

    data = path.read_bytes()
    mode, original_length, _tolerance, payload = decode_container(data)
    decoders = {
        "Run-length": lab6.run_length_decoding,
        "Coordinate": lambda value: lab6.coordinate_decoding(
            value,
            original_length,
        ),
        "List smoothing": lambda value: value,
        "Lossy compression": lab6.run_length_decoding,
    }
    values = decoders[mode](payload)
    output_bytes = bytes(int(value) % 256 for value in values)
    output_path = Path(f"{path}.decompressed")
    output_path.write_bytes(output_bytes)

    print(f"Compressed bytes (first {PREVIEW_ITEMS}): {list(data[:PREVIEW_ITEMS])!r}")
    print(f"Decompressed bytes (first {PREVIEW_ITEMS}): {values[:PREVIEW_ITEMS]!r}")
    input_size = len(data)
    output_size = len(output_bytes)
    ratio = output_size / input_size if input_size else None
    ratio_text = "n/a (empty input)" if ratio is None else f"{ratio:.3f}"
    print(
        f"Compressed size:   {input_size:,} bytes\n"
        f"Decompressed size: {output_size:,} bytes\n"
        f"Expansion ratio (output/input): {ratio_text}\n"
        f"Output file: {output_path}"
    )


def encode_container(mode, original_length, tolerance, payload):
    """Serialize mode metadata and list payload into bytes (GUI format)."""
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


def decode_container(data):
    """Read the container created by ``encode_container``."""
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
        restore_pairs(payload),
    )


def restore_pairs(payload):
    """Restore pair-shaped JSON items to tuples for decoder functions."""
    if isinstance(payload, list) and all(
        isinstance(item, list) and len(item) == 2 for item in payload
    ):
        return [tuple(item) for item in payload]
    return payload


def main():
    print("=" * 60)
    print(" COMP1023 Lab 6 - List Compression and Reconstruction")
    print(" Importing: lab6.py")
    print("=" * 60)
    print()
    print("Please choose an option:")
    print("  1) Run a test case (cases 21-30 are bonus tasks)")
    print("  2) Try a function with your own input")
    print("  3) Compress a file (Bonus, not counted for marks)")
    print("  4) Decompress a file (Bonus, not counted for marks)")
    print("  5) Quit")
    choice = input("Enter an option number (1/2/3/4/5): ").strip()
    try:
        if choice == "1":
            line = input(
                "Enter a test case number (1-20, or 21-30 for bonus tasks): ",
            ).strip()
            if not line.isdigit():
                print("Please enter a number.")
                return
            run_case(int(line))
        elif choice == "2":
            try_function_flow()
        elif choice == "3":
            compress_flow()
        elif choice == "4":
            decompress_flow()
        elif choice == "5":
            pass
        else:
            print("Please choose 1, 2, 3, 4, or 5.")
    except Exception as error:
        print(f"Error: {error}")


if __name__ == "__main__":
    main()
