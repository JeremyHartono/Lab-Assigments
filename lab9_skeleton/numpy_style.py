"""Teaching-rule checks before importing student code, not a security sandbox."""
import ast
from pathlib import Path

TASKS = {"align_shapes", "broadcast_shape", "expand_to"}
SHAPE_TASKS = {"align_shapes", "broadcast_shape"}
NUMPY_CALLS = {
    "align_shapes": set(), "broadcast_shape": set(),
    "expand_to": {"copy", "array", "asarray", "reshape", "expand_dims", "repeat", "zeros", "ones"},
}
SHAPE_BUILTINS = {"len", "max", "tuple", "list", "range", "zip", "enumerate"}
LOOPS = (ast.For, ast.AsyncFor, ast.While, ast.ListComp, ast.SetComp,
         ast.DictComp, ast.GeneratorExp)


def analyze_source(source, task_name):
    try:
        tree = ast.parse(source)
    except SyntaxError as error:
        return [f"Syntax error: {error}"]
    errors = []
    functions = {n.name: n for n in tree.body if isinstance(n, ast.FunctionDef)}
    if task_name not in functions:
        return [f"Missing function: {task_name}"]
    for node in tree.body:
        if isinstance(node, ast.Import):
            if [(a.name, a.asname) for a in node.names] != [("numpy", "np")]:
                errors.append("Only import numpy as np is allowed")
        elif isinstance(node, ast.FunctionDef):
            if node.name not in TASKS or node.decorator_list or node.args.defaults or any(node.args.kw_defaults):
                errors.append("Keep only the three undecorated task functions, without defaults")
        elif not (isinstance(node, ast.Expr) and isinstance(node.value, ast.Constant)
                  and isinstance(node.value.value, str)):
            errors.append("At module level, keep only the NumPy import and three task functions")
    for name, function in functions.items():
        numpy_calls = NUMPY_CALLS.get(name, set())
        methods = {"append"} if name in SHAPE_TASKS else {"copy", "reshape", "repeat"}
        builtins = SHAPE_BUILTINS if name in SHAPE_TASKS else {"len", "range", "zip", "enumerate", "tuple", "list"}
        # The provided parameter annotations describe inputs; they are not
        # operations performed by the student's implementation.
        for node in (child for statement in function.body for child in ast.walk(statement)):
            if isinstance(node, LOOPS):
                if not (name in TASKS and isinstance(node, ast.For)):
                    errors.append(f"{name} line {node.lineno}: for loops may inspect shape axes only; no other loops/comprehensions")
            elif isinstance(node, (ast.Import, ast.ImportFrom, ast.Lambda, ast.AsyncFunctionDef)):
                errors.append(f"{name} line {node.lineno}: nested imports/functions and lambdas are not allowed")
            elif isinstance(node, ast.FunctionDef) and node is not function:
                errors.append(f"{name} line {node.lineno}: nested functions are not allowed")
            elif isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name) and node.value.id == "np":
                if node.attr not in numpy_calls | ({"float64", "newaxis"} if name not in SHAPE_TASKS else set()):
                    errors.append(f"{name} line {node.lineno}: np.{node.attr} is not allowed in this task")
            elif isinstance(node, ast.Call):
                call = node.func
                allowed = False
                if isinstance(call, ast.Name):
                    allowed = call.id in builtins | TASKS
                elif isinstance(call, ast.Attribute):
                    if isinstance(call.value, ast.Name) and call.value.id == "np":
                        allowed = call.attr in numpy_calls
                    else:
                        allowed = call.attr in methods
                if not allowed:
                    errors.append(f"{name} line {node.lineno}: unsupported call; see this task's allowed operations")
    return list(dict.fromkeys(errors))


def check_numpy_style(task_name):
    path = Path(__file__).resolve().parent / "lab9.py"
    errors = analyze_source(path.read_text(encoding="utf-8"), task_name)
    print(f"{task_name}: implementation rules {'FAIL' if errors else 'PASS'}")
    for error in errors:
        print(f"  {error}")
    return not errors
