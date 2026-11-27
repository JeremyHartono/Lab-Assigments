"""COMP1023 Lab 6 Exercise - List Compression and Reconstruction

Your task is to implement 2 types of encoding and decoding algorithms:
run-length encoding and coordinate encoding.

Please note that we also have 2 optional tasks:
list smoothing and lossy compression.

Please refer to the Lab 6 lab page for more details.

Required Implementations:
    run_length_encoding(given_list)
    run_length_decoding(encoded_list)
    coordinate_encoding(given_list)
    coordinate_decoding(encoded_list, length)

Optional Implementations:
    list_smoothing(given_list, tolerance=2)
    lossy_compression(given_list, tolerance=2)

Example:
    To test your implementation, please run either:
        python3 main_cli.py
        python3 main_gui.py
"""


def run_length_encoding(given_list):
    """Represent consecutive equal values as ``(value, count)`` pairs.

    Args:
        given_list: A list of values. Values only need to support equality.

    Returns:
        A list of pairs, one for each consecutive run. An empty input returns
        ``[]``.

    Example:
        ``[1, 1, 1, 2, 2, 4]`` becomes ``[(1, 3), (2, 2), (4, 1)]``.
    """
    if not given_list: #give empty list if user input nothing
        return []

    result = [] #empty list
    value = given_list[0] #first element of the list with count 1
    count = 1

    for i in range(1, len(given_list)):
        if given_list[i] == value:  #if the given element is the same as previous
            count += 1

        else:
            result.append((value, count)) #append tuple to the list if the element is different with previous one
            value = given_list[i] #reset the value 
            count = 1 #reset the count 

    
    result.append((value, count))
    return result

def run_length_decoding(encoded_list):
    """Expand ``(value, count)`` pairs into the original list.

    Args:
        encoded_list: Pairs such as ``[(4, 3), (2, 2)]``.

    Returns:
        The expanded list. A pair with count zero contributes no values.

    Example:
        ``[(1, 3), (2, 2), (4, 1)]`` becomes ``[1, 1, 1, 2, 2, 4]``.
    """
    result = []

    for value, count in encoded_list:
        for i in range(count):
            result.append(value)

    return result

def coordinate_encoding(given_list):
    """Represent each non-zero value as an ``(index, value)`` pair.

    Args:
        given_list: A list in which zero-like values should be omitted.

    Returns:
        A list of pairs in increasing index order. An empty input returns
        ``[]``.

    Example:
        ``[0, 0, 5, 0, 3]`` becomes ``[(2, 5), (4, 3)]``.
    """
    result = []
    for index, value in enumerate(given_list):

        if value != 0:
            result.append((index, value))

    return result

def coordinate_decoding(encoded_list, length):
    """Rebuild a fixed-length list from ``(index, value)`` pairs.

    Args:
        encoded_list: Pairs such as ``[(2, 5), (4, 3)]``.
        length: Length of the original list.

    Returns:
        A list of ``length`` values; unlisted positions are zero.

    Example:
        ``coordinate_decoding([(2, 5), (4, 3)], 5)`` returns
        ``[0, 0, 5, 0, 3]``.
    """
    result = [0] * length
    for index, value in encoded_list:
        result[index] = value
    
    return result



def list_smoothing(given_list, tolerance=2):
    """Make nearby values in a list use the same output value.

    Read the list from left to right. Copy the first value to the output.
    For every later value, compare it with the *last value already written to
    the output list*:

    - If the difference is at most ``tolerance``, append the same value as
      the last value already written to the output.
    - Otherwise, append the current input value unchanged.

    For example, with tolerance ``2``, ``[5, 7, 8, 15, 14]`` becomes
    ``[5, 5, 8, 15, 15]``. The value ``8`` is compared with the last output
    value ``5``, so it starts a new output value because their difference is
    ``3``.

    Args:
        given_list: A list of integer-like values.
        tolerance: The largest difference that may be smoothed together.

    Returns:
        A new list with the same length as ``given_list``.

    Example:
        ``[10, 11, 12, 40, 41, 43, 100, 99]`` with tolerance ``2`` becomes
        ``[10, 10, 10, 40, 40, 43, 100, 100]``.
    """
    pass


def lossy_compression(given_list, tolerance=2):
    """Smooth a list and then run-length encode the smoothed values.

    Args:
        given_list: A list of integer-like values.
        tolerance: Passed to :func:`list_smoothing`.

    Returns:
        A list of ``(value, count)`` pairs describing an approximation of the
        original list.

    Example:
        ``[10, 11, 12, 40, 41, 43, 100, 99]`` with tolerance ``2`` becomes
        ``[(10, 3), (40, 2), (43, 1), (100, 2)]``.
    """
    pass
