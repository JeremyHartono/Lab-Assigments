"""Provided subprocess runner: keeps student failures out of the HTML renderer."""
import contextlib
import importlib
import json
import os
from pathlib import Path
import sys
import traceback
import numpy as np

# The worker runs as a script; import tasks from the lab root, not the cwd.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))


def check_array(value, shape):
    if value is None:
        raise RuntimeError('Returned None. The function may still contain pass or be missing a return.')
    if value is False:
        raise RuntimeError('Returned False for a valid example. Check your shape compatibility and target checks.')
    if not isinstance(value, np.ndarray):
        raise RuntimeError(f'Expected a NumPy array, received {type(value).__name__}.')
    if value.shape != shape:
        raise RuntimeError(f'Expected shape {shape}, received {value.shape}.')
    if value.dtype != np.float64:
        raise RuntimeError(f'Expected float64, received {value.dtype}.')
    if not np.isfinite(value).all():
        raise RuntimeError('The array contains NaN or infinity.')


def execute(request):
    tasks = importlib.import_module('lab9')
    if request['kind'] == 'step':
        name = request['name']
        function = getattr(tasks, name)
        if name == 'align_shapes':
            actual = function((2, 1), (3,))
            expected = ((2, 1), (1, 3))
        elif name == 'broadcast_shape':
            actual = function((2, 1), (3,))
            expected = (True, (2, 3))
        else:
            array = np.array([[10.], [20.]])
            before = array.copy()
            actual = function(array, (2, 3))
            check_array(actual, (2, 3))
            if not np.array_equal(before, array):
                raise RuntimeError('expand_to modified its input.')
            expected = np.array([[10., 10., 10.], [20., 20., 20.]])
            return {'ok': bool(np.allclose(actual, expected, rtol=1e-9, atol=1e-9)),
                    'message': 'Example: [[10], [20]] → [[10, 10, 10], [20, 20, 20]].'}
        correct = type(actual) is type(expected) and actual == expected
        if name == 'broadcast_shape':
            correct = correct and len(actual) == 2 and type(actual[0]) is bool and type(actual[1]) is tuple
        return {'ok': bool(correct), 'message': f'Expected {expected!r}; received {actual!r}.'}
    image = np.array(request['image'], dtype=np.float64)
    adjustment = np.array(request['adjustment'], dtype=np.float64)
    before_image, before_adjustment = image.copy(), adjustment.copy()
    # Diagnose the student function before the provided addition helper can
    # hide a wrong dtype through its final float64 conversion.
    expand = tasks.expand_to
    def checked_expand(array, shape):
        before = array.copy()
        result = expand(array, shape)
        check_array(result, shape)
        if not np.array_equal(before, array):
            raise RuntimeError('expand_to modified its input.')
        return result
    tasks.expand_to = checked_expand
    helper = importlib.import_module('broadcast_add')
    result = helper.broadcast_add(image, adjustment)
    check_array(result, image.shape)
    if not np.array_equal(image, before_image) or not np.array_equal(adjustment, before_adjustment):
        raise RuntimeError('A student function modified an input array.')
    return {'ok': True, 'array': result.tolist()}


def main():
    destination = Path(sys.argv[1])
    request = json.loads(sys.stdin.read())
    try:
        # Student print statements must not corrupt the worker response.
        with open(os.devnull, 'w') as silent, contextlib.redirect_stdout(silent), contextlib.redirect_stderr(silent):
            response = execute(request)
    except BaseException as error:
        location = ''
        if isinstance(error, SyntaxError):
            location = f' (lab9.py line {error.lineno})'
        else:
            frames = [frame for frame in traceback.extract_tb(error.__traceback__)
                      if Path(frame.filename).name == 'lab9.py']
            if frames:
                location = f' (lab9.py line {frames[-1].lineno})'
        response = {'ok': False, 'message': f'{type(error).__name__}{location}: {error}'[:1500]}
    destination.write_text(json.dumps(response, allow_nan=False))


if __name__ == '__main__':
    main()
