"""Three tasks for broadcasting arrays with at most three dimensions.

Shapes contain positive sizes; () represents a scalar. Array inputs use
float64. Task 2 returns (compatible, result_shape); Task 3 returns False
when expansion to the target is impossible.
Do not modify inputs or clip values. Loops may inspect shape dimensions, never array elements.
"""
import numpy as np


def align_shapes(shape_a: tuple[int, ...], shape_b: tuple[int, ...]):
    """Task 1: pad the LEFT of the shorter shape with ones.

    Inputs: shape tuples with 0 to 3 dimensions, with positive sizes.
    Output: (aligned_a, aligned_b), two tuples with the same length.
    Only align here; do not check whether the dimensions are compatible.
    Add leading ones only; do not insert axes in the middle or at the end.
    The provided image code prepares row/column adjustment shapes for you.

    Examples:
        (2, 4, 3), (3,) -> ((2, 4, 3), (1, 1, 3))
        (2, 1), (3,) -> ((2, 1), (1, 3))
        (), (3,) -> ((1,), (3,))
        (2,), (3,) -> ((2,), (3,))  # aligned, but not compatible

    Hints:
    1. Use len(...) to find each shape's rank and max(...) for the larger.
    2. Subtract each rank from the larger rank to count missing dimensions.
    3. (1,) * 2 gives (1, 1); (1, 1) + (3,) gives (1, 1, 3).
    4. Return both padded tuples. Do not always pad to three dimensions:
       two 1D shapes should remain 1D. Two scalar shapes stay ().
    """
    rank = max(len(shape_a), len(shape_b))
    aligned_a = (1,) * (rank - len(shape_a)) + tuple(shape_a)
    aligned_b = (1,) * (rank - len(shape_b)) + tuple(shape_b)
    return aligned_a, aligned_b


def broadcast_shape(shape_a: tuple[int, ...], shape_b: tuple[int, ...]):
    """Task 2: return (compatible, result_shape).

    You may use align_shapes to align the shapes. At each aligned position:
    - if sizes match, keep the size;
    - if either is 1, use the other size;
    - otherwise immediately return (False, ()).
    For success, return (True, common_shape). The first value is a boolean;
    use the second value only when compatible is True.
    If incompatible, always return exactly (False, ()). The empty tuple
    is a placeholder, NOT a scalar result. (True, ()) is a valid scalar
    result; (False, ()) means broadcasting is impossible.

    Examples:
        (2, 1, 3), (1, 4, 1) -> (True, (2, 4, 3))
        (2, 4, 3), (4,) -> (False, ())  # last sizes 3 and 4 conflict
        (), (2, 3) -> (True, (2, 3))
        (), () -> (True, ())

    Hints:
    1. Align the two shapes; Task 1 can help with this.
    2. Start with an empty list, and compare sizes using zip or indices.
    3. Use if/elif/else and .append(...) to collect compatible sizes.
    4. Return (True, tuple(your_list)) after checking all dimensions.
    Unpack the result as: compatible, result_shape = broadcast_shape(...)
    Check `if not compatible` before using result_shape.
    For two scalars, (True, ()) means compatible with scalar output shape ().
    """
    aligned_a, aligned_b = align_shapes(shape_a, shape_b)
    result = []
    for size_a, size_b in zip(aligned_a, aligned_b):
        if size_a == size_b:
            result.append(size_a)
        elif size_a == 1:
            result.append(size_b)
        elif size_b == 1:
            result.append(size_a)
        else:
            return False, ()
    return True, tuple(result)


def expand_to(array: np.ndarray, target_shape: tuple[int, ...]):
    """Task 3: expand an array to EXACTLY target_shape, or return False.

    Both input and target have 0 to 3 dimensions. Sizes are positive.
    Task 2 provides a compatibility flag and a common shape. Before
    expanding, consider whether broadcasting is possible and whether the
    common shape matches the requested target.

    Add size-1 axes on the left, then repeat values along axes of size 1 to
    reach the target shape. Keep the values in their original order. For
    example, shape (3,) can become (1, 2, 3); shape (2,) cannot become (1,)
    because that would discard a value.

    Return an array of the target shape without changing the input.

    Examples:
        [[10], [20]], shape (2, 1), target (2, 3)
        -> [[10, 10, 10], [20, 20, 20]]
        [5, 0, -5], shape (3,), target (1, 2, 3)
        -> [[[5, 0, -5], [5, 0, -5]]]
        [10, 20], shape (2,), target (1,) -> False (cannot shrink)
        [10, 20], shape (2,), target (3,) -> False (incompatible)

    After checking the target, expand it with shape operations and np.repeat:
    - You may use align_shapes(array.shape, target_shape) to get the padded input
      shape; reshape the input to that shape.
    - Inspect each axis of target_shape. If the current size is 1 and the
      target size is larger, repeat along that axis only.
    - np.repeat(values, 3, axis=1) repeats values along axis 1.

    np.newaxis inserts a size-1 axis. For example,
    values[np.newaxis, np.newaxis, :] changes (3,) to (1, 1, 3).
    It does NOT repeat the data by itself. reshape handles different ranks
    without separate 1D/2D/3D cases. Loop only over axes (at most three),
    never pixels. Do not use np.broadcast_to.
    """
    target_shape = tuple(target_shape)
    compatible, common_shape = broadcast_shape(array.shape, target_shape)
    # The common shape must be exactly the target; otherwise the array would
    # need to shrink (e.g. (2,) -> (1,)) or the shapes conflict.
    if not compatible or common_shape != target_shape:
        return False

    aligned_shape, _ = align_shapes(array.shape, target_shape)
    result = array.reshape(aligned_shape).copy()
    for axis in range(len(target_shape)):
        if result.shape[axis] == 1 and target_shape[axis] > 1:
            result = np.repeat(result, target_shape[axis], axis=axis)
    return result