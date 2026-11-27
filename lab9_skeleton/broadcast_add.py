"""Provided broadcasting addition used by tests and the image preview."""
import numpy as np
import lab9 as tasks


def broadcast_add(a, b):
    """Use the three student tasks to add arrays with at most three axes.

    False means incompatible shapes or an unfinished/invalid helper result.
    """
    shape_result = tasks.broadcast_shape(a.shape, b.shape)
    if not isinstance(shape_result, tuple) or len(shape_result) != 2:
        return False
    compatible, shape = shape_result
    if type(compatible) is not bool or not compatible or not isinstance(shape, tuple):
        return False
    expanded_a = tasks.expand_to(a, shape)
    expanded_b = tasks.expand_to(b, shape)
    if not isinstance(expanded_a, np.ndarray) or not isinstance(expanded_b, np.ndarray):
        return False
    if expanded_a.shape != shape or expanded_b.shape != shape:
        return False
    return np.array(expanded_a + expanded_b, dtype=np.float64)
