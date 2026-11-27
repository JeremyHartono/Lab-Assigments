import sys
import os
import traceback
import json
import importlib

# Shared tester configuration (read-only for students).
MODULE_NAME = (
    "lab7_solution"
    if os.path.isfile(os.path.join(os.path.dirname(__file__), "lab7_solution.py"))
    else "lab7"
)
TESTCASE_DIR = "testcases_all" if MODULE_NAME == "lab7_solution" else "testcases_public"

def load_lab7():
    try:
        return importlib.import_module(MODULE_NAME)
    except ImportError:
        print(f"Error: Could not import {MODULE_NAME}.py. Make sure it is in the same folder.")
        sys.exit(1)

def print_separator():
    print("=" * 60)

def fetch_grid_from_data(data):
    """ Helper function to load the grid from the referenced grid_file path """
    grid_file = data.get("grid_file")
    if grid_file and os.path.exists(grid_file):
        try:
            with open(grid_file, 'r') as f:
                return json.load(f)
        except Exception as e:
            print(f"Error reading grid file '{grid_file}': {e}")
            return None
    elif "grid" in data:
        # Fallback if grid is still embedded directly
        return data["grid"]
    else:
        print(f"Error: No 'grid_file' or 'grid' found in test case.")
        return None

def interactive_test(lab7):
    print("\n--- Manual Mickey's Music Adventure ---")
    try:
        print("\nEnter starting position:")
        start_row = int(input("  Row: "))
        start_col = int(input("  Col: "))
        start_pos = [start_row, start_col]
        
        moves_input = input("Enter moves separated by space (e.g., S E S E E N): ").strip().upper()
        moves = moves_input.split() if moves_input else []
        
        print("\nUsing default 5x5 Park Grid:")
        grid = [
            [0, 0, 1, 0, 3],
            [0, 2, 1, 0, 0],
            [0, 0, 0, 2, 0],
            [1, 1, 0, 1, 1],
            [3, 0, 2, 0, 0]
        ]
        
        for row in grid:
            print(f"  {row}")
            
    except ValueError:
        print("Invalid input format. Please try again.")
        return

    try:
        print("\n--- Testing Task 1 (First Move Only) ---")
        if moves:
            next_pos = lab7.calculate_next_step(start_pos.copy(), moves[0], grid)
            print(f"Start: {start_pos}, Move: {moves[0]} -> Next Position: {next_pos}")
        else:
            print("No moves provided for Task 1 test.")

        print("\n--- Testing Task 2 (Assess Start Tile) ---")
        tile_status = lab7.assess_tile(start_pos, grid)
        print(f"Tile at {start_pos} is: {tile_status}")

        print("\n--- Testing Task 3 (Simulate Path) ---")
        report = lab7.simulate_path(start_pos.copy(), moves, grid)
        for line in report:
            print(line)
            
        print_separator()
    except Exception as e:
        print("\n[!] An error occurred while running your code:")
        traceback.print_exc()
        print_separator()

def parse_input_file(filepath):
    try:
        with open(filepath, 'r') as f:
            data = json.load(f)
            return data
    except Exception as e:
        print(f"Error parsing JSON/TXT file {filepath}: {e}")
        return None

EXPECTED_KEYS = {"TASK1": "expected_pos", "TASK2": "expected_status", "TASK3": "expected_report", "ALL": "expected_report"}

def check_single_result(filepath, mode, result):
    """ Compare the result with the paired output file (e.g. input1.txt -> output1.txt), if it exists """
    folder, filename = os.path.split(filepath)
    out_filepath = os.path.join(folder, filename.replace("input", "output", 1))
    if out_filepath == filepath or not os.path.exists(out_filepath):
        print("\nNo paired output file found, so the result was not checked.")
        return

    with open(out_filepath, 'r') as f:
        try:
            expected = json.load(f).get(EXPECTED_KEYS[mode])
        except Exception as e:
            print(f"\nCould not read {out_filepath}: {e}")
            return

    print(f"\n---- Check against {out_filepath} ----")
    if result == expected:
        print("PASSED")
    else:
        print(f"FAILED\n Expected: {expected}\n Got: {result}")

def run_single_test_case(lab7):
    filepath = input(f"Enter the path to the input file (e.g., {TESTCASE_DIR}/input1.txt): ")
    if not os.path.exists(filepath):
        print(f"File not found: {filepath}")
        return

    data = parse_input_file(filepath)
    if not data:
        return

    grid = fetch_grid_from_data(data)
    if not grid:
        return

    try:
        mode = data.get("mode", "ALL")
        
        if mode == "TASK1":
            pos = data["current_pos"]
            direction = data["direction"]
            print(f"\n[Mode: TASK 1 ONLY]")
            print(f"Grid File: {data.get('grid_file', 'Embedded')}")
            print(f"Pos: {pos}, Direction: {direction}")
            result = lab7.calculate_next_step(pos, direction, grid)
            print("\n---- Result ----")
            print(f"Calculated Next Step: {result}")
            check_single_result(filepath, mode, result)

        elif mode == "TASK2":
            pos = data["pos"]
            print(f"\n[Mode: TASK 2 ONLY]")
            print(f"Grid File: {data.get('grid_file', 'Embedded')}")
            print(f"Pos: {pos}")
            result = lab7.assess_tile(pos, grid)
            print("\n---- Result ----")
            print(f"Tile Assessment: {result}")
            check_single_result(filepath, mode, result)

        elif mode == "TASK3" or mode == "ALL":
            start_pos = data["start_pos"]
            moves = data["moves"]
            print(f"\n[Mode: TASK 3 / ALL]")
            print(f"Grid File: {data.get('grid_file', 'Embedded')}")
            print(f"Start: {start_pos}, Moves: {moves}")
            report = lab7.simulate_path(start_pos, moves, grid)
            print("\n---- Result ----")
            for line in report:
                print(line)
            check_single_result(filepath, mode, report)

        print_separator()
    except Exception as e:
        print("\n[!] An error occurred while running your code:")
        traceback.print_exc()
        print_separator()

def case_sort_key(filename):
    """ Sort input files by case number, so input2 comes before input10 (with or without zero padding) """
    case_no = os.path.splitext(filename)[0][len("input"):]
    return (int(case_no), filename) if case_no.isdigit() else (float("inf"), filename)

def run_all_public_test_cases(lab7):
    testcase_dir = TESTCASE_DIR
    if not os.path.exists(testcase_dir):
        print(f"Directory not found: {testcase_dir}")
        return

    # Check for both .txt and .json files
    input_files = [f for f in os.listdir(testcase_dir) if f.startswith("input") and (f.endswith(".txt") or f.endswith(".json"))]
    input_files.sort(key=case_sort_key)

    if not input_files:
        print(f"No input files found in {testcase_dir}")
        return

    print(f"\nRunning {len(input_files)} test cases...")
    print_separator()

    passed = 0
    for filename in input_files:
        filepath = os.path.join(testcase_dir, filename)
        out_filename = filename.replace("input", "output")
        out_filepath = os.path.join(testcase_dir, out_filename)

        print(f"Testing {filename}...", end=" ")

        data = parse_input_file(filepath)
        if not data:
            print("FAILED (Invalid input format)")
            continue

        if not os.path.exists(out_filepath):
            print(f"FAILED (Missing {out_filename})")
            continue

        with open(out_filepath, 'r') as f:
            try:
                expected = json.load(f)
            except Exception as e:
                print(f"FAILED (Invalid output format: {e})")
                continue

        grid = fetch_grid_from_data(data)
        if not grid:
            print("FAILED (Could not load grid file)")
            continue

        is_passed = False
        try:
            mode = data.get("mode", "ALL")

            if mode == "TASK1":
                result = lab7.calculate_next_step(data["current_pos"], data["direction"], grid)
                if result == expected.get("expected_pos"):
                    is_passed = True
                else:
                    print(f"FAILED\n Expected: {expected.get('expected_pos')}\n Got: {result}")

            elif mode == "TASK2":
                result = lab7.assess_tile(data["pos"], grid)
                if result == expected.get("expected_status"):
                    is_passed = True
                else:
                    print(f"FAILED\n Expected: {expected.get('expected_status')}\n Got: {result}")

            elif mode == "TASK3" or mode == "ALL":
                result = lab7.simulate_path(data["start_pos"], data["moves"], grid)
                if result == expected.get("expected_report"):
                    is_passed = True
                else:
                    print(f"FAILED\n Expected: {expected.get('expected_report')}\n Got: {result}")
            else:
                print("FAILED (Unknown mode)")
                continue

            if is_passed:
                print("PASSED")
                passed += 1

        except Exception as e:
            print(f"FAILED (Error: {type(e).__name__}: {e})")

    print_separator()
    print(f"Result: {passed}/{len(input_files)} test cases passed.")

def main():
    print_separator()
    print(" COMP1023 Lab 7 - Mickey's Music Adventure Console ")
    print(f" Importing: {MODULE_NAME}.py")
    print_separator()

    if os.getcwd() not in sys.path:
        sys.path.insert(0, os.getcwd())

    lab7 = load_lab7()

    while True:
        print("\nPlease choose an option:")
        print(" 1) Run all test cases")
        print(" 2) Run a single test case")
        print(" 3) Run a manual test case")
        print(" 4) Quit")
        
        choice = input("Enter an option number (1/2/3/4): ")

        if choice == '3':
            interactive_test(lab7)
        elif choice == '2':
            run_single_test_case(lab7)
        elif choice == '1':
            run_all_public_test_cases(lab7)
        elif choice == '4':
            print("Exiting...")
            break
        else:
            print("Invalid option. Please try again.")

if __name__ == '__main__':
    main()
