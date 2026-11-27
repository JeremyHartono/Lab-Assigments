"""Test your Lab 9 functions and generate the interactive image preview."""
import argparse
import html
import tempfile
from datetime import datetime
import importlib
import json
import subprocess
import sys
import webbrowser
from pathlib import Path

import numpy as np
from numpy_style import check_numpy_style

ROOT = Path(__file__).resolve().parent
FUNCTIONS = {
    'TASK1': ('lab9', 'align_shapes'),
    'TASK2': ('lab9', 'broadcast_shape'),
    'TASK3': ('lab9', 'expand_to'),
    'ALL': ('broadcast_add', 'broadcast_add'),
}


def arguments_for(mode, case):
    if mode in ('TASK1', 'TASK2'):
        return tuple(case['shape_a']), tuple(case['shape_b'])
    if mode == 'TASK3':
        return np.array(case['array'], dtype=np.float64), tuple(case['target_shape'])
    return np.array(case['a'], dtype=np.float64), np.array(case['b'], dtype=np.float64)


def matches(mode, actual, expected):
    if mode == 'TASK1':
        return (type(actual) is tuple and len(actual) == 2
                and all(type(shape) is tuple for shape in actual)
                and actual == tuple(tuple(shape) for shape in expected))
    if mode == 'TASK2':
        return (type(actual) is tuple and len(actual) == 2
                and type(actual[0]) is bool and type(actual[1]) is tuple
                and actual == (expected[0], tuple(expected[1])))
    if expected is False:
        return actual is False
    return (isinstance(actual, np.ndarray)
            and actual.dtype == np.dtype(expected['dtype'])
            and actual.shape == tuple(expected['shape'])
            and np.allclose(actual, np.array(expected['values'], dtype=np.float64),
                            rtol=1e-9, atol=1e-9))


def run_case(directory, number):
    """Read one input/output pair and compare function return values."""
    try:
        data = json.loads((directory / f'input{number}.txt').read_text())
        expected = json.loads((directory / f'output{number}.txt').read_text())['expected_results']
        mode = data['mode']
        module_name, name = FUNCTIONS[mode]
        cases = data['cases']
        if not cases or len(cases) != len(expected):
            raise ValueError('Each input example needs one expected result')
        print(f'\nCase {number} — {name}')
        required = ('align_shapes', 'broadcast_shape', 'expand_to') if mode == 'ALL' else (name,)
        if not all(check_numpy_style(task) for task in required):
            return False
        function = getattr(importlib.import_module(module_name), name)
    except Exception as error:
        print(f'Case {number}: FAIL ({type(error).__name__}: {error})')
        return False

    passed = 0
    for index, (case, answer) in enumerate(zip(cases, expected), 1):
        actual = None
        error = None
        unchanged = True
        try:
            args = arguments_for(mode, case)
            arrays = [arg for arg in args if isinstance(arg, np.ndarray)]
            originals = [array.copy() for array in arrays]
            actual = function(*args)
            unchanged = all(np.array_equal(array, original)
                            for array, original in zip(arrays, originals))
            correct = matches(mode, actual, answer) and unchanged
        except Exception as exception:
            error = f'{type(exception).__name__}: {exception}'
            correct = False
        if correct:
            passed += 1
        else:
            print(f'  Example {index}: FAIL\n    input: {case!r}')
            print(f'    actual: {error if error is not None else repr(actual)}')
            print(f'    expected: {answer!r}')
            if not unchanged:
                print('    Input array was modified')
    success = passed == len(cases)
    print(f'Case {number}: {"PASS" if success else "FAIL"} ({passed}/{len(cases)} examples)')
    return success


def run_all(directory):
    numbers = sorted(int(path.stem[5:]) for path in directory.glob('input*.txt'))
    if not numbers:
        print(f'No test cases found in {directory}')
        return False
    results = [run_case(directory, number) for number in numbers]
    print(f'\n{directory.name.capitalize()} tests: {sum(results)}/{len(results)} pairs passed')
    return all(results)



def make_image():
    # A tiny original pixel landscape: sky, sun, hills and foreground.
    palette = [[112, 184, 232], [255, 218, 100], [76, 140, 114], [40, 98, 96], [186, 210, 144]]
    rows = ["000000000000", "000000011000", "000000011000", "000000000000",
            "000220000000", "002222003300", "022222233330", "222222333333",
            "444444444444", "444444444444"]
    return np.array([[palette[int(code)] for code in row] for row in rows], dtype=np.float64)


def vector(values):
    return "[" + ", ".join(f"{value:.12g}" for value in values) + "]"


def run_student(request):
    """Run each tiny example separately; never import student code here."""
    with tempfile.TemporaryDirectory(prefix="lab9-preview-") as temporary:
        output = Path(temporary) / "result.json"
        try:
            run = subprocess.run(
                [sys.executable, str(ROOT / "preview" / "worker.py"), str(output)],
                input=json.dumps(request), text=True, stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL, timeout=3,
            )
            if run.returncode != 0 or not output.exists():
                return {"ok": False, "message": "Student process stopped unexpectedly. Check your code and run the public tests."}
            return json.loads(output.read_text())
        except subprocess.TimeoutExpired:
            return {"ok": False, "message": "Timed out after 3 seconds. Check for an endless loop or an unexpectedly large calculation."}
        except (OSError, ValueError) as error:
            return {"ok": False, "message": f"Could not run this example: {error}"}


def swatches(array, original, expected=None):
    display = np.clip(array, 0, 255).astype(int)
    cells = []
    for row in range(array.shape[0]):
        for col in range(array.shape[1]):
            red, green, blue = display[row, col]
            message = (f"Pixel ({row}, {col}) | original RGB {vector(original[row, col])}"
                       f" → raw result {vector(array[row, col])}"
                       f" → displayed RGB {vector(display[row, col])}")
            wrong = False
            if expected is not None:
                message += f" | reference RGB {vector(expected[row, col])}"
                wrong = not np.allclose(array[row, col], expected[row, col], rtol=1e-9, atol=1e-9)
                if wrong:
                    message += " | DIFFERENT from reference"
            css = ' class="wrong-pixel"' if wrong else ''
            cells.append(f'<span{css} title="{html.escape(message, quote=True)}" style="background:rgb({red},{green},{blue})"></span>')
    return f'<div class="pixels" style="grid-template-columns:repeat({array.shape[1]},1fr)">{"".join(cells)}</div>'


def card(title, goal, image, result=None, error=None, expected=None, reference_demo=False):
    heading = f'<h2>{html.escape(title)}</h2><p class="goal">{html.escape(goal)}</p>'
    if expected is None:
        return f'<article>{heading}{swatches(image, image)}<p class="reference">All effects start from this image.</p></article>'
    if error is not None:
        status = '<p class="verdict fail">Result unavailable</p>'
        own = (f'<div class="pending">{html.escape(error)}'
               '<p>Fix your code, run python main.py --preview, then refresh. Reference is still available.</p></div>')
    else:
        different = ~np.isclose(result, expected, rtol=1e-9, atol=1e-9)
        pixels = int(np.count_nonzero(np.any(different, axis=2)))
        channels = int(np.count_nonzero(different))
        if pixels == 0:
            status = '<p class="verdict pass">Matches reference for this example</p>'
        else:
            status = (f'<p class="verdict fail">{pixels}/{image.shape[0] * image.shape[1]} pixels differ '
                      f'({channels} RGB values).</p><p class="note">Outlined pixels differ; hover to compare raw RGB.</p>')
        own = swatches(result, image, expected)
    views = ('<div data-view="result">' + own + '</div>'
             + '<div data-view="reference" hidden>' + swatches(expected, image) + '</div>'
             + '<div data-view="original" hidden>' + swatches(image, image) + '</div>')
    controls = ('<div class="view-buttons" role="group" aria-label="Choose image">'
                '<button type="button" data-show="result" aria-pressed="true">Your result</button>'
                '<button type="button" data-show="reference" aria-pressed="false">Reference</button>'
                '<button type="button" data-show="original" aria-pressed="false">Original</button></div>')
    if reference_demo:
        controls = controls.replace('Your result</button>', 'Example result</button>')
    return f'<article>{heading}{views}{controls}<div class="result-status">{status}</div></article>'


def step_status():
    statuses = []
    for label, name in [("1 · Align shapes", "align_shapes"),
                        ("2 · Find result shape", "broadcast_shape"),
                        ("3 · Expand an array", "expand_to")]:
        answer = run_student({"kind": "step", "name": name})
        ready = answer.get("ok", False)
        message = answer.get("message", "Check your function.")
        statuses.append(f'<span class="step" title="{html.escape(message, quote=True)}">'
                        f'{label}: <strong>{"example passed" if ready else "check this task"}</strong></span>')
    return '<div class="steps">' + ''.join(statuses) + '</div>'


def make_adjustments(image):
    """Shared demonstration inputs for the interactive and static previews."""
    height, width, _ = image.shape
    row_offsets = np.linspace(-45, 45, height).reshape(height, 1, 1)
    column_offsets = np.linspace(-45, 45, width).reshape(1, width, 1)
    # A small circular light pattern. The students' function only receives
    # the resulting array, so no image-specific logic is needed in the provided addition helper.
    y = np.linspace(-1, 1, height)[:, None]
    x = np.linspace(-1, 1, width)[None, :]
    pixel_offsets = (45 - 60 * (x * x + y * y))[:, :, None]
    return [
        ("Brighter", "All channels +25 → a brighter image.", np.array(25.0)),
        ("Warm tint", "Red +35, blue −25 → a warmer image.", np.array([35., 0., -25.])),
        ("Cool tint", "Red −20, blue +35 → a cooler image.", np.array([-20., 0., 35.])),
        ("More green", "Green +25 → a greener image.", np.array([0., 25., 0.])),
        ("Row lighting", "Top rows darker, bottom rows brighter (−45 to +45).", row_offsets),
        ("Column lighting", "Left columns darker, right columns brighter (−45 to +45).", column_offsets),
        ("Spotlight", "Brighten the center and darken the edges equally across RGB.", pixel_offsets),
    ]


def render_preview(destination, reference_demo=False):
    image = make_image()
    cards = [card("Original RGB", "The starting image, with no changes.", image)]
    matches = 0
    for title, goal, adjustment in make_adjustments(image):
        goal += f" Adjustment shape: {adjustment.shape}."
        # Ground truth is independent of every student function.
        expected = image + adjustment
        response = run_student({"kind": "effect", "image": image.tolist(), "adjustment": adjustment.tolist()})
        result = None
        error = response.get("message") if not response.get("ok") else None
        if response.get("ok"):
            result = np.array(response["array"], dtype=np.float64)
            matches += int(np.allclose(result, expected, rtol=1e-9, atol=1e-9))
        cards.append(card(title, goal, image, result, error, expected, reference_demo))
    document = """<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Lab 9 · Image Broadcasting Preview</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#f5f3ed;color:#193d3b;font:15px/1.55 system-ui,sans-serif}
main{max-width:1520px;margin:auto;padding:32px 24px}h1{font-size:clamp(28px,4vw,42px);line-height:1.15;margin:8px 0 16px}
.eyebrow{font-size:12px;letter-spacing:.12em}.grid{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:16px;margin-top:24px}
article{min-width:0;padding:16px;background:white;border:1px solid #d9dfd6;border-radius:12px}h2{font-size:18px;margin:0 0 10px}
.goal{min-height:72px;color:#425e5a;font-size:14px}
.pixels{display:grid;aspect-ratio:1.2;overflow:hidden;border-radius:5px}.pixels span{display:block}.pixels .wrong-pixel{box-shadow:inset 0 0 0 2px #e0006a}.pixels span:hover{outline:2px solid #fff;outline-offset:-2px}
p{margin:10px 0}.pending{color:#945018;overflow-wrap:anywhere;background:#fff4df;padding:16px;border-radius:6px;min-height:240px}
.steps{display:flex;flex-wrap:wrap;gap:8px;margin:16px 0}.step{background:white;border:1px solid #d9dfd6;border-radius:6px;padding:6px 10px;font-size:inherit}
.result-status{margin-top:10px;padding:8px 10px;background:#f5f7f3;border-radius:6px}.result-status p{margin:0}.result-status .note{margin-top:4px}.verdict{font-size:13px;font-weight:600}.pass{color:#236638}.fail{color:#a33238}.view-buttons{display:flex;gap:4px}.view-buttons button{font-size:12px;padding:7px 4px}.view-buttons button[aria-pressed="true"]{background:#193d3b;color:white}
.note{color:#526a65;font-size:13px}
.instructions,.run-status{font-size:15px}.instructions .note,.run-status .note{font-size:inherit}.section-label{font-weight:600}.run-status{margin-top:20px;padding:16px 20px;background:#eaf0e9;border:1px solid #ced9cd;border-radius:10px}.run-status p:first-child{margin-top:0}.run-status p:last-child{margin-bottom:0}.run-status .steps{margin:12px 0}
button{font:inherit;cursor:pointer;border:1px solid #b7c8bd;border-radius:6px;background:#f1f6f0;color:#193d3b;padding:7px 12px;width:100%;margin-top:10px}button:focus-visible{outline:3px solid #3e8eab;outline-offset:2px}
.reference{font-size:13px;margin-top:10px;padding:8px 0;color:#526a65}
[hidden]{display:none!important}@media(max-width:900px){.grid{grid-template-columns:repeat(2,minmax(0,1fr))}}@media(max-width:540px){.grid{grid-template-columns:1fr}main{padding:24px 16px}.goal{min-height:0}}
</style></head><body><main><header><div class="eyebrow">COMP 1023 / LAB 9</div><h1>One function, many image adjustments.</h1>
<div class="instructions"><p class="section-label">About this preview</p><p>The provided broadcast_add uses your three tasks on the same (10, 12, 3) image. Compare your result with Reference or Original; hover over pixels for RGB values.</p>
<p class="note">Captions describe the intended changes; pictures show your code’s output. Colors are clipped to 0–255 for display only. After editing your code, run python main.py --preview and refresh; refreshing alone does not execute Python.</p>
<p class="note">Reference comparisons use values before display clipping, with a small floating-point tolerance. Each task indicator checks one small example; use the test files to check correctness.</p></div>
</header>"""
    document += '<section class="run-status" aria-label="Latest run results"><p class="section-label">Latest run</p>'
    document += f'<p><strong>{matches}/7 preview examples match the reference.</strong></p>'
    document += f'<p class="note">Generated: {datetime.now().astimezone().isoformat(timespec="seconds")}.</p>'
    document += step_status()
    document += '</section>'
    document += '<section class="grid" aria-label="Original image and task results">' + ''.join(cards) + '</section></main>'
    document += """<script>
for (const button of document.querySelectorAll('[data-show]')) {
  button.addEventListener('click', () => {
    const card = button.closest('article');
    for (const view of card.querySelectorAll('[data-view]')) {
      view.hidden = view.dataset.view !== button.dataset.show;
    }
    for (const choice of card.querySelectorAll('[data-show]')) {
      choice.setAttribute('aria-pressed', String(choice === button));
    }
  });
}
</script></body></html>"""
    if reference_demo:
        document = document.replace(
            'The provided broadcast_add uses your three tasks on the same (10, 12, 3) image. Compare your result with Reference or Original; hover over pixels for RGB values.',
            'This completed example uses the reference implementation on the same (10, 12, 3) image. Compare Example result with Reference or Original; hover over pixels for RGB values.')
        document = document.replace(
            'Captions describe the intended changes; pictures show your code’s output. Colors are clipped to 0–255 for display only. After editing your code, run python main.py --preview and refresh; refreshing alone does not execute Python.',
            'Captions describe each adjustment. Colors are clipped to 0–255 for display only. To view your own code’s output, run python main.py --preview in your extracted starter folder.')
        document = document.replace('Latest run results', 'Reference demonstration results').replace('>Latest run<', '>Reference demonstration<')
    destination = Path(destination)
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(document, encoding="utf-8")
    print(f"Preview: {destination.resolve()} ({matches}/7 examples match the reference; 8 preview cards)")
    return destination


def show_preview(open_browser=True):
    try:
        destination = render_preview(ROOT / 'preview' / 'index.html')
    except Exception as error:
        print(f'Could not generate preview: {type(error).__name__}: {error}')
        return False
    if open_browser:
        try:
            opened = webbrowser.open(destination.resolve().as_uri())
        except Exception:
            opened = False
        if not opened:
            print(f'Open this file in your browser: {destination.resolve()}')
    print('After editing your code, select Preview again to regenerate the page.')
    return True


def menu_test(arguments, hidden):
    # Each menu action starts fresh so saved student edits are loaded.
    command = [sys.executable, str(Path(__file__).resolve()), *arguments]
    if hidden:
        command.append('--hidden')
    subprocess.run(command, check=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    choice = parser.add_mutually_exclusive_group()
    choice.add_argument('--preview', action='store_true', help='generate and open the image preview')
    parser.add_argument('--no-open', action='store_true', help='generate preview without opening a browser')
    choice.add_argument('--all', action='store_true', help='run all test pairs')
    choice.add_argument('--case', type=int, help='run one numbered test pair')
    parser.add_argument('--hidden', action='store_true', help='use instructor test files')
    options = parser.parse_args()
    directory = ROOT / 'testcases' / ('hidden' if options.hidden else 'public')
    if options.no_open and not options.preview:
        parser.error('--no-open requires --preview')
    if options.preview:
        return 0 if show_preview(not options.no_open) else 1
    if options.all:
        return 0 if run_all(directory) else 1
    if options.case is not None:
        return 0 if run_case(directory, options.case) else 1
    while True:
        print('\nLab 9 — Tests and preview\n1) Run all tests\n2) Run one test\n3) Generate and open preview\n4) Quit')
        try:
            selected = input('Choose 1, 2, 3 or 4: ').strip()
            if selected == '1':
                menu_test(['--all'], options.hidden)
            elif selected == '2':
                numbers = sorted(int(path.stem[5:]) for path in directory.glob('input*.txt'))
                if not numbers:
                    print(f'No test cases found in {directory}')
                    continue
                number = input(f'Test number ({numbers[0]}–{numbers[-1]}): ').strip()
                if number.isdigit() and int(number) in numbers:
                    menu_test(['--case', number], options.hidden)
                else:
                    print('Please enter one of the available test numbers.')
            elif selected == '3':
                show_preview()
            elif selected == '4':
                return 0
            else:
                print('Please choose 1, 2, 3 or 4.')
        except (EOFError, KeyboardInterrupt):
            return 0


if __name__ == '__main__':
    raise SystemExit(main())
