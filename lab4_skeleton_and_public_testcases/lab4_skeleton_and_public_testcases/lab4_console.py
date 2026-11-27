import sys
import json
from pathlib import Path
import os
import traceback

MODULENAME = 'lab4'
TESTCASE_DIR = 'testcases/public'

def load_lab4():
    try:
        import lab4
        return lab4
    except ImportError:
        print(f"Error: Could not import {MODULENAME}.py. Make sure it is in the same folder.")
        sys.exit(1)

def print_separator():
    print("=" * 60)

def load_json_text(filepath):
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception as e:
        print(f"Error parsing JSON from {filepath}: {e}")
        return None

def interactive_test(lab4):
    print("\n--- Maunal Test ---")
    try:
        hp = int(input("1. Enter current HP: "))
        max_hp = int(input("2. Enter max HP: "))
        att_type = input("3. Enter attacking type (NORMAL, FIRE, WATER, GRASS, ELECTRIC, GHOST): ").strip().upper()
        def_type = input("4. Enter defending type (NORMAL, FIRE, WATER, GRASS, ELECTRIC, GHOST): ").strip().upper()
        base_dmg = float(input("5. Enter base damage: "))
        rnd_val = float(input("6. Enter random value (0.0 to 1.0): "))
        acc = float(input("7. Enter accuracy (0.0 to 1.0): "))
        crit_rate = float(input("8. Enter critical rate (0.0 to 1.0): "))
    except ValueError:
        print("Invalid input format. Please try again.")
        return

    try:
        hp_cond = lab4.task1(hp, max_hp)
        dmg_mult = lab4.task2(att_type, def_type)
        final_dmg, msg, is_critical = lab4.task3(base_dmg, rnd_val, acc, crit_rate, dmg_mult)

        print("\n---- Result ----")
        print(f"HP Condition (Task 1): {hp_cond}")
        print(f"Damage Multiplier (Task 2): {dmg_mult}")
        print(f"Final Damage & Message (Task 3): {final_dmg}, {msg}, Critical: {is_critical}")
        print_separator()
    except Exception as e:
        print("\n[!] An error occurred while running your code:")
        traceback.print_exc()
        print_separator()

def run_single_test_case(lab4):
    filepath = input(f"Enter the path to the input file (e.g., {TESTCASE_DIR}/input01.txt): ")
    if not os.path.exists(filepath):
        print(f"File not found: {filepath}")
        return

    data = load_json_text(filepath)
    if not data:
        return

    mode = data.get("mode", "ALL")
    try:
        print(f"\n[Mode: {mode}]")
        if mode == "TASK1":
            print(f"HP: {data['hp']}, Max HP: {data['max_hp']}")
            hp_cond = lab4.task1(data['hp'], data['max_hp'])
            print(f"\nResult -> HP Condition: {hp_cond}")

        elif mode == "TASK2":
            print(f"Attacker: {data['attacking_type']}, Defender: {data['defending_type']}")
            dmg_mult = lab4.task2(data['attacking_type'], data['defending_type'])
            print(f"\nResult -> Damage Multiplier: {dmg_mult}")

        elif mode == "TASK3":
            print(f"Base Dmg: {data['base_damage']}, Rand: {data['random_value']}, Acc: {data['accuracy']}, Crit: {data['critical_rate']}, Mult: {data['damage_multiple']}")
            final_dmg, msg, is_crit = lab4.task3(data['base_damage'], data['random_value'], data['accuracy'], data['critical_rate'], data['damage_multiple'])
            print(f"\nResult -> Final Damage: {final_dmg}, Message: {msg}, Critical: {is_crit}")

        elif mode == "ALL":
            hp_cond = lab4.task1(data['hp'], data['max_hp'])
            dmg_mult = lab4.task2(data['attacking_type'], data['defending_type'])
            final_dmg, msg, is_crit = lab4.task3(data['base_damage'], data['random_value'], data['accuracy'], data['critical_rate'], dmg_mult)
            print("\n---- Result ----")
            print(f"HP Condition: {hp_cond}")
            print(f"Damage Multiplier: {dmg_mult}")
            print(f"Final Damage & Message: {final_dmg}, {msg}, Critical: {is_crit}")

        print_separator()
    except Exception as e:
        print("\n[!] An error occurred while running your code:")
        traceback.print_exc()
        print_separator()

def run_all_public_test_cases(lab4):
    if not os.path.exists(TESTCASE_DIR):
        print(f"Directory not found: {TESTCASE_DIR}")
        return

    input_files = sorted([f for f in os.listdir(TESTCASE_DIR) if f.startswith("input") and f.endswith(".txt")])
    if not input_files:
        print(f"No input files found in {TESTCASE_DIR}")
        return

    print(f"\nRunning {len(input_files)} public test cases...")
    print_separator()

    passed = 0
    for filename in input_files:
        inpath = os.path.join(TESTCASE_DIR, filename)
        outpath = os.path.join(TESTCASE_DIR, filename.replace("input", "output"))

        print(f"Testing {filename}...", end=" ")
        if not os.path.exists(outpath):
            print("FAILED (Missing expected output file)")
            continue

        case_in = load_json_text(inpath)
        case_out = load_json_text(outpath)
        if not case_in or not case_out:
            print("FAILED (Invalid JSON)")
            continue

        mode = case_in.get("mode", "ALL")
        is_passed = True
        error_msg = ""

        try:
            if mode == "TASK1":
                got = lab4.task1(case_in['hp'], case_in['max_hp'])
                if str(got) != str(case_out['expected_hp_condition']):
                    is_passed = False
                    error_msg = f"Expected {case_out['expected_hp_condition']}, Got {got}"

            elif mode == "TASK2":
                got = lab4.task2(case_in['attacking_type'], case_in['defending_type'])
                if float(got) != float(case_out['expected_multiplier']):
                    is_passed = False
                    error_msg = f"Expected {case_out['expected_multiplier']}, Got {got}"

            elif mode == "TASK3":
                f_dmg, msg, is_crit = lab4.task3(case_in['base_damage'], case_in['random_value'], case_in['accuracy'], case_in['critical_rate'], case_in['damage_multiple'])
                if (float(f_dmg) != float(case_out['expected_final_damage']) or
                    msg != case_out['expected_message'] or
                    is_crit != case_out['expected_is_critical']):
                    is_passed = False
                    error_msg = f"Mismatch in Task 3 outputs"

            elif mode == "ALL":
                hp_cond = lab4.task1(case_in['hp'], case_in['max_hp'])
                dmg_mult = lab4.task2(case_in['attacking_type'], case_in['defending_type'])
                f_dmg, msg, is_crit = lab4.task3(case_in['base_damage'], case_in['random_value'], case_in['accuracy'], case_in['critical_rate'], dmg_mult)

                if (str(hp_cond) != str(case_out['expected_hp_condition']) or
                    float(dmg_mult) != float(case_out['expected_multiplier']) or
                    float(f_dmg) != float(case_out['expected_final_damage']) or
                    msg != case_out['expected_message'] or
                    is_crit != case_out['expected_is_critical']):
                    is_passed = False
                    error_msg = "Mismatch in integrated outputs"

            if is_passed:
                print("PASSED")
                passed += 1
            else:
                print(f"FAILED ({error_msg})")

        except Exception as e:
            print(f"FAILED (Error: {type(e).__name__}: {e})")

    print_separator()
    print(f"Result: {passed}/{len(input_files)} test cases passed.")

def main():
    print_separator()
    print(" COMP1023 Lab 4 - Pokémon Statistics Calculator")
    print(f" Importing: {MODULENAME}.py")
    print_separator()

    if os.getcwd() not in sys.path:
        sys.path.insert(0, os.getcwd())

    lab4 = load_lab4()

    while True:
        print("\nPlease choose an option:")
        print("  1) Run all public test cases")
        print("  2) Run a single public test case")
        print("  3) Run a manual test case")
        print("  4) Quit")

        choice = input("Enter an option number (1/2/3/4): ")

        if choice == '3':
            interactive_test(lab4)
        elif choice == '2':
            run_single_test_case(lab4)
        elif choice == '1':
            run_all_public_test_cases(lab4)
        elif choice == '4':
            print("Exiting...")
            break
        else:
            print("Invalid option. Please try again.")

if __name__ == '__main__':
    main()
