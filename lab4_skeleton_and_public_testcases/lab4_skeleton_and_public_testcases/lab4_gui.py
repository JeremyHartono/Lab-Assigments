from __future__ import annotations
import importlib
import json
from pathlib import Path
from typing import Any
import tkinter as tk
from tkinter import ttk, messagebox
import traceback

MODULENAME = 'lab4'
TESTCASE_DIR = 'testcases/public'

def project_root() -> Path:
    return Path(__file__).resolve().parent

def available_cases() -> list[str]:
    folder = project_root() / TESTCASE_DIR
    if not folder.exists():
        return []
    caseset: set[str] = set()
    for p in folder.glob("input*.txt"):
        name = p.stem
        if len(name) == 7 and name.startswith("input"):
            caseset.add(name[-2:])
    return sorted(list(caseset))

def import_student_module():
    try:
        return importlib.import_module(MODULENAME)
    except Exception as e:
        raise ImportError(f"Cannot import {MODULENAME}.\nOriginal error: {e}") from None

class Lab4App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("COMP 1023 Lab 4 - Pokémon Statistics Calculator Visualizer")
        self.geometry("1100x700")

        try:
            self.mod = import_student_module()
        except Exception as e:
            messagebox.showerror("Import error", str(e))
            self.mod = None

        self.case_numbers = available_cases()
        self.build_ui()
        if self.case_numbers:
            self.load_case_to_view()

    def build_ui(self) -> None:
        nb = ttk.Notebook(self)
        nb.pack(fill="both", expand=True)

        self.tab_play = ttk.Frame(nb)
        self.tab_cases = ttk.Frame(nb)

        nb.add(self.tab_play, text="Manual Testcases")
        nb.add(self.tab_cases, text="Given Testcases")

        self.build_playground_tab(self.tab_play)
        self.build_testcases_tab(self.tab_cases)

    def build_playground_tab(self, parent: ttk.Frame) -> None:
        tasks_frame = ttk.LabelFrame(parent, text="Task Testing")
        tasks_frame.pack(fill="both", expand=True, padx=12, pady=12)

        tasks_frame.columnconfigure(0, weight=1, uniform="col")
        tasks_frame.columnconfigure(1, weight=1, uniform="col")
        tasks_frame.columnconfigure(2, weight=1, uniform="col")
        tasks_frame.rowconfigure(0, weight=0)
        tasks_frame.rowconfigure(1, weight=1)

        # COLUMN 0: Task 1
        ft1_in = ttk.LabelFrame(tasks_frame, text="Task 1 Input")
        ft1_in.grid(row=0, column=0, sticky="nsew", padx=5, pady=5)

        ttk.Label(ft1_in, text="Current HP:").pack(anchor="w", padx=8, pady=2)
        self.pg_t1_hp = ttk.Entry(ft1_in)
        self.pg_t1_hp.pack(fill="x", padx=8, pady=2)
        self.pg_t1_hp.insert(0, "100")

        ttk.Label(ft1_in, text="Max HP:").pack(anchor="w", padx=8, pady=2)
        self.pg_t1_maxhp = ttk.Entry(ft1_in)
        self.pg_t1_maxhp.pack(fill="x", padx=8, pady=2)
        self.pg_t1_maxhp.insert(0, "100")

        ttk.Button(ft1_in, text="Run Task 1", command=self.run_task1).pack(pady=8)

        ft1_out = ttk.LabelFrame(tasks_frame, text="Task 1 Output")
        ft1_out.grid(row=1, column=0, sticky="nsew", padx=5, pady=5)
        self.pg_t1_out = tk.Text(ft1_out, height=3)
        self.pg_t1_out.pack(fill="both", expand=True, padx=8, pady=8)

        # COLUMN 1: Task 2
        ft2_in = ttk.LabelFrame(tasks_frame, text="Task 2 Input")
        ft2_in.grid(row=0, column=1, sticky="nsew", padx=5, pady=5)

        ttk.Label(ft2_in, text="Attacking Type:").pack(anchor="w", padx=8, pady=2)
        self.pg_t2_att = ttk.Combobox(ft2_in, values=["NORMAL", "FIRE", "WATER", "GRASS", "ELECTRIC", "GHOST"], state="readonly")
        self.pg_t2_att.pack(fill="x", padx=8, pady=2)
        self.pg_t2_att.set("FIRE")

        ttk.Label(ft2_in, text="Defending Type:").pack(anchor="w", padx=8, pady=2)
        self.pg_t2_def = ttk.Combobox(ft2_in, values=["NORMAL", "FIRE", "WATER", "GRASS", "ELECTRIC", "GHOST"], state="readonly")
        self.pg_t2_def.pack(fill="x", padx=8, pady=2)
        self.pg_t2_def.set("WATER")

        ttk.Button(ft2_in, text="Run Task 2", command=self.run_task2).pack(pady=8)

        ft2_out = ttk.LabelFrame(tasks_frame, text="Task 2 Output")
        ft2_out.grid(row=1, column=1, sticky="nsew", padx=5, pady=5)
        self.pg_t2_out = tk.Text(ft2_out, height=3)
        self.pg_t2_out.pack(fill="both", expand=True, padx=8, pady=8)

        # COLUMN 2: Task 3
        ft3_in = ttk.LabelFrame(tasks_frame, text="Task 3 Input")
        ft3_in.grid(row=0, column=2, sticky="nsew", padx=5, pady=5)

        ttk.Label(ft3_in, text="Base Damage:").pack(anchor="w", padx=8, pady=2)
        self.pg_t3_dmg = ttk.Entry(ft3_in)
        self.pg_t3_dmg.pack(fill="x", padx=8, pady=2)
        self.pg_t3_dmg.insert(0, "40.0")

        ttk.Label(ft3_in, text="Random Value (0.0-1.0):").pack(anchor="w", padx=8, pady=2)
        self.pg_t3_rnd = ttk.Entry(ft3_in)
        self.pg_t3_rnd.pack(fill="x", padx=8, pady=2)
        self.pg_t3_rnd.insert(0, "0.1")

        ttk.Label(ft3_in, text="Accuracy (0.0-1.0):").pack(anchor="w", padx=8, pady=2)
        self.pg_t3_acc = ttk.Entry(ft3_in)
        self.pg_t3_acc.pack(fill="x", padx=8, pady=2)
        self.pg_t3_acc.insert(0, "0.95")

        ttk.Label(ft3_in, text="Critical Rate (0.0-1.0):").pack(anchor="w", padx=8, pady=2)
        self.pg_t3_crit = ttk.Entry(ft3_in)
        self.pg_t3_crit.pack(fill="x", padx=8, pady=2)
        self.pg_t3_crit.insert(0, "0.2")

        ttk.Label(ft3_in, text="Damage Multiple:").pack(anchor="w", padx=8, pady=2)
        self.pg_t3_mult = ttk.Entry(ft3_in)
        self.pg_t3_mult.pack(fill="x", padx=8, pady=2)
        self.pg_t3_mult.insert(0, "0.5")

        ttk.Button(ft3_in, text="Run Task 3", command=self.run_task3).pack(pady=8)

        ft3_out = ttk.LabelFrame(tasks_frame, text="Task 3 Output")
        ft3_out.grid(row=1, column=2, sticky="nsew", padx=5, pady=5)
        self.pg_t3_out = tk.Text(ft3_out, height=6)
        self.pg_t3_out.pack(fill="both", expand=True, padx=8, pady=8)

    def build_testcases_tab(self, parent: ttk.Frame) -> None:
        info = ttk.Label(parent, text=f"Loads JSON testcase files from {TESTCASE_DIR} and checks your outputs.", justify="left")
        info.pack(anchor="w", padx=12, pady=8)

        top = ttk.Frame(parent)
        top.pack(fill="x", padx=12, pady=4)

        ttk.Label(top, text="Case:").pack(side="left")
        self.case_var = tk.StringVar(value=self.case_numbers[0] if self.case_numbers else "01")
        self.case_combo = ttk.Combobox(top, textvariable=self.case_var, values=self.case_numbers, width=6, state="readonly")
        self.case_combo.pack(side="left", padx=8)
        self.case_combo.bind("<<ComboboxSelected>>", lambda event: self.load_case_to_view())

        ttk.Button(top, text="Run Test", command=self.run_loaded_case).pack(side="left", padx=4)

        self.case_status = ttk.Label(top, text="", font=("Helvetica", 11, "bold"))
        self.case_status.pack(side="left", padx=12)

        split = ttk.PanedWindow(parent, orient="horizontal")
        split.pack(fill="both", expand=True, padx=12, pady=8)

        left = ttk.Frame(split)
        right = ttk.Frame(split)
        split.add(left, weight=1)
        split.add(right, weight=1)

        ttk.Label(left, text="inputXX.txt (JSON)").pack(anchor="w")
        self.input_view = tk.Text(left, height=25, width=50)
        self.input_view.pack(fill="both", expand=True)

        ttk.Label(right, text="outputXX.txt (expected JSON)").pack(anchor="w")
        self.output_view = tk.Text(right, height=25, width=50)
        self.output_view.pack(fill="both", expand=True)

        self.loaded_case_in = None
        self.loaded_case_out = None

    def run_task1(self):
        if not self.mod: return
        try:
            hp = int(self.pg_t1_hp.get().strip())
            max_hp = int(self.pg_t1_maxhp.get().strip())
            res = self.mod.task1(hp, max_hp)
            self.pg_t1_out.delete("1.0", tk.END)
            self.pg_t1_out.insert("1.0", str(res))
        except Exception as e:
            messagebox.showerror("Error", str(e))
            traceback.print_exc()

    def run_task2(self):
        if not self.mod: return
        try:
            att = self.pg_t2_att.get().strip()
            dfnd = self.pg_t2_def.get().strip()
            res = self.mod.task2(att, dfnd)
            self.pg_t2_out.delete("1.0", tk.END)
            self.pg_t2_out.insert("1.0", str(res))
        except Exception as e:
            messagebox.showerror("Error", str(e))
            traceback.print_exc()

    def run_task3(self):
        if not self.mod: return
        try:
            dmg = float(self.pg_t3_dmg.get().strip())
            rnd = float(self.pg_t3_rnd.get().strip())
            acc = float(self.pg_t3_acc.get().strip())
            crit = float(self.pg_t3_crit.get().strip())
            mult = float(self.pg_t3_mult.get().strip())
            f_dmg, msg, is_crit = self.mod.task3(dmg, rnd, acc, crit, mult)
            res = f"Damage: {f_dmg}\nMessage: {msg}\nCritical: {is_crit}"
            self.pg_t3_out.delete("1.0", tk.END)
            self.pg_t3_out.insert("1.0", res)
        except Exception as e:
            messagebox.showerror("Error", str(e))
            traceback.print_exc()

    def load_case_to_view(self, event=None) -> None:
        caseno = self.case_var.get()
        inpath = project_root() / TESTCASE_DIR / f"input{caseno}.txt"
        outpath = project_root() / TESTCASE_DIR / f"output{caseno}.txt"
        try:
            self.loaded_case_in = json.loads(inpath.read_text(encoding="utf-8"))
            self.loaded_case_out = json.loads(outpath.read_text(encoding="utf-8"))

            self.input_view.delete("1.0", tk.END)
            self.input_view.insert("1.0", json.dumps(self.loaded_case_in, indent=4))
            self.output_view.delete("1.0", tk.END)
            self.output_view.insert("1.0", json.dumps(self.loaded_case_out, indent=4))
            self.case_status.config(text=f"Loaded case {caseno}", foreground="black")
        except Exception as e:
            messagebox.showerror("Load error", str(e))

    def run_loaded_case(self) -> None:
        if self.mod is None:
            messagebox.showerror("Error", "Module is not imported.")
            return
        if self.loaded_case_in is None or self.loaded_case_out is None:
            messagebox.showinfo("Run", "Load a case first.")
            return

        caseno = self.case_var.get()
        mode = self.loaded_case_in.get("mode", "ALL")
        is_passed = True

        try:
            if mode == "TASK1":
                got = self.mod.task1(self.loaded_case_in["hp"], self.loaded_case_in["max_hp"])
                if str(got) != str(self.loaded_case_out["expected_hp_condition"]):
                    is_passed = False
            elif mode == "TASK2":
                got = self.mod.task2(self.loaded_case_in["attacking_type"], self.loaded_case_in["defending_type"])
                if float(got) != float(self.loaded_case_out["expected_multiplier"]):
                    is_passed = False
            elif mode == "TASK3":
                f_dmg, msg, is_crit = self.mod.task3(self.loaded_case_in["base_damage"], self.loaded_case_in["random_value"], self.loaded_case_in["accuracy"], self.loaded_case_in["critical_rate"], self.loaded_case_in["damage_multiple"])
                if (float(f_dmg) != float(self.loaded_case_out["expected_final_damage"]) or
                    msg != self.loaded_case_out["expected_message"] or
                    is_crit != self.loaded_case_out["expected_is_critical"]):
                    is_passed = False
            elif mode == "ALL":
                hp_cond = self.mod.task1(self.loaded_case_in["hp"], self.loaded_case_in["max_hp"])
                dmg_mult = self.mod.task2(self.loaded_case_in["attacking_type"], self.loaded_case_in["defending_type"])
                f_dmg, msg, is_crit = self.mod.task3(self.loaded_case_in["base_damage"], self.loaded_case_in["random_value"], self.loaded_case_in["accuracy"], self.loaded_case_in["critical_rate"], dmg_mult)

                if (str(hp_cond) != str(self.loaded_case_out["expected_hp_condition"]) or
                    float(dmg_mult) != float(self.loaded_case_out["expected_multiplier"]) or
                    float(f_dmg) != float(self.loaded_case_out["expected_final_damage"]) or
                    msg != self.loaded_case_out["expected_message"] or
                    is_crit != self.loaded_case_out["expected_is_critical"]):
                    is_passed = False

            if is_passed:
                self.case_status.config(text=f"Case {caseno} PASS", foreground="green")
            else:
                self.case_status.config(text=f"Case {caseno} FAIL", foreground="red")
        except Exception as e:
            messagebox.showerror("Run error", str(e))
            self.case_status.config(text=f"Case {caseno} ERROR", foreground="red")
            traceback.print_exc()

if __name__ == "__main__":
    app = Lab4App()
    app.mainloop()
