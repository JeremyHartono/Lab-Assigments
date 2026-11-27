"""Choose a task, then one maze or a group of mazes to check."""

from copy import deepcopy
import sys

import maze_core


def check_stairs():
    expected = {-2: 0, -1: 0, 0: 1, 1: 1, 2: 2, 3: 3, 4: 5, 5: 8, 10: 89}
    for steps, count in expected.items():
        actual = maze_solver.count_stair_ways(steps)
        if type(actual) is not int or actual != count:
            raise AssertionError(f"paths({steps}): expected {count}, got {actual!r}")


def check_parse(maze):
    original = deepcopy(maze)
    actual = maze_solver.parse_maze(maze)
    if not isinstance(actual, tuple) or len(actual) != 3:
        raise AssertionError('parse_maze must return (start, end, teleport_info)')
    start, end, pairs = actual
    positions = {}
    for row_index, row in enumerate(maze):
        for column, cell in enumerate(row):
            if 'A' <= cell <= 'Z':
                positions.setdefault(cell, []).append([column, row_index])
    if start != positions['S'][0] or end != positions['E'][0]:
        raise AssertionError(f"Expected start/end {(positions['S'][0], positions['E'][0])}, got {(start, end)}")
    if not isinstance(pairs, list):
        raise AssertionError('teleport_info must be a list')
    normalized = []
    for pair in pairs:
        if not isinstance(pair, list) or len(pair) != 3:
            raise AssertionError('Each pair must be [letter, [x1, y1], [x2, y2]]')
        if any(not isinstance(position, list) or len(position) != 2 for position in pair[1:]):
            raise AssertionError('Teleporter positions must be [x, y] lists')
        normalized.append((pair[0], tuple(sorted(tuple(position) for position in pair[1:]))))
    wanted = [(letter, tuple(sorted(tuple(position) for position in cells)))
              for letter, cells in positions.items() if letter not in ('S', 'E')]
    if sorted(normalized) != sorted(wanted):
        raise AssertionError(f'Expected teleporter pairs {wanted}, got {pairs!r}')
    if maze != original:
        raise AssertionError('parse_maze should not change the input grid')


def check_path(name, maze, data, mode):
    original = deepcopy(maze)
    check_parse(maze)
    start, end, pairs = maze_solver.parse_maze(maze)
    function = maze_solver.find_shortest_path_dfs if mode == 'shortest' else maze_solver.find_max_score_path
    result = function(maze, start, end, pairs)
    verdict = maze_core.evaluate_result(maze, start, end, pairs, result, mode, data)
    if verdict['title'] != 'Correct':
        raise AssertionError(f"{name}: {verdict['message']}")
    if maze != original:
        raise AssertionError(f'{name}: the input maze was changed by the search')


def task_cases(task, include_large, maze_name=None):
    cases = []
    if task in ('0', '-1'):
        cases.append(('Task 0: warm-up', check_stairs))
    for name, data in maze_core.TEST_MAZES.items():
        if maze_name is not None and name != maze_name:
            continue
        if maze_name is None and name == 'labyrinth_xl' and not include_large:
            continue
        maze, _ = maze_core.get_test_maze(name)
        if task in ('1', '-1'):
            cases.append((f"Task 1: {data['name']}", lambda maze=maze: check_parse(maze)))
        for number, mode in (('2', 'shortest'), ('3', 'max_score')):
            if task in (number, '-1'):
                cases.append((f"Task {number}: {data['name']}",
                              lambda name=name, maze=maze, data=data, mode=mode: check_path(name, maze, data, mode)))
    return cases


def read_choice(prompt, allowed):
    while True:
        choice = input(prompt).strip().lower()
        if choice in allowed:
            return choice
        print('Please enter one of: ' + ', '.join(allowed))


def main():
    print('COMP 1023 Lab 8: practice checks')
    print('0: Warm-up\n1: Parse the maze\n2: Shortest path\n3: Maximum score\n-1: All tasks')
    try:
        task = read_choice('Which task? ', ('0', '1', '2', '3', '-1'))
        include_large = False
        maze_name = None
        if task != '0':
            print('0: All small maps\n-1: All maps, including optional Labyrinth XL')
            maze_names = list(maze_core.TEST_MAZES)
            for number, name in enumerate(maze_names, 1):
                print(f"{number}: {maze_core.TEST_MAZES[name]['name']}")
            allowed = ('0', '-1') + tuple(str(number) for number in range(1, len(maze_names) + 1))
            selected = read_choice('Which map? ', allowed)
            include_large = selected == '-1'
            if selected not in ('0', '-1'):
                maze_name = maze_names[int(selected) - 1]
    except (EOFError, KeyboardInterrupt):
        print('\nChecks cancelled. Run this file again when you are ready.')
        return 1

    global maze_solver
    try:
        import maze_solver
    except Exception as error:
        print(f'Cannot load maze_solver.py: {maze_core.format_solver_error(error)}')
        return 1

    cases = task_cases(task, include_large, maze_name)
    failed = 0
    for name, check in cases:
        try:
            check()
            print(f'[PASS] {name}')
        except NotImplementedError as error:
            failed += 1
            print(f'[TODO] {name}: {error}')
        except Exception as error:
            failed += 1
            print(f'[FAIL] {name}: {maze_core.format_solver_error(error)}')
    print(f'\n{len(cases) - failed}/{len(cases)} checks passed. These are practice checks, not a grade.')
    if task != '0' and not include_large and maze_name is None:
        print('Labyrinth XL was skipped. Both testers use the maps in maze_core.py.')
    return 1 if failed else 0


if __name__ == '__main__':
    sys.exit(main())
