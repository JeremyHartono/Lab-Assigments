"""
COMP 1023 Lab 8: Maze Core Utilities
Helper functions for maze operations.

Notes:
- Stepping onto a teleporter (A-Z, excluding 'S' and 'E') immediately teleports to its paired cell.
- Every teleporter letter in the supplied mazes appears exactly twice.
- Teleporting does not add an extra step.
"""

from pathlib import Path
import traceback


def format_solver_error(error):
    """Show the error and the deepest student-code location, when available."""
    message = f'{type(error).__name__}: {error}'
    if isinstance(error, (AssertionError, NotImplementedError)):
        return message
    filename, line_number, source_line = None, None, None
    if isinstance(error, SyntaxError):
        filename, line_number, source_line = error.filename, error.lineno, error.text
    else:
        for frame in traceback.extract_tb(error.__traceback__):
            if Path(frame.filename).name == 'maze_solver.py':
                filename, line_number, source_line = frame.filename, frame.lineno, frame.line
    if filename and Path(filename).name == 'maze_solver.py' and line_number:
        message += f'\n  maze_solver.py, line {line_number}'
        if source_line and source_line.strip():
            message += f'\n    {source_line.strip()}'
    return message


# Test mazes with expected solutions
TEST_MAZES = {
    'easy': {
        'maze': """####
#SE#
####""",
        'shortest_length': 1,
        'max_score': 0,
        'name': 'Easy (4x3)'
    },
    
    'medium': {
        'maze': """#####
#S1A#
#2#3#
#A4E#
#####""",
        'shortest_length': 4,
        'max_score': 5,
        'name': 'Medium (5×5)'
    },
    
    'hard': {
        'maze': """#######
#S12#E#
#3#456#
#678#9#
#######""",
        'shortest_length': 6,
        'max_score': 39,
        'name': 'Hard (7×5)'
    },
    
    'complex': {
        'maze': """###########
#S23A4567E#
#1#2##8#90#
#345#67#12#
#89A12#456#
###########""",
        'shortest_length': 10,
        'max_score': 100,
        'name': 'Complex (11×6)'
    },
    
    'no_path': {
        'maze': """#####
#S#E#
#####""",
        'shortest_length': None,
        'max_score': 0,
        'name': 'No Path Test'
    },

    'teleport_fest': {
        'maze': """###########
#S1A2B3C4E#
#1#2##8#90#
#D45#67#1C#
#9B0A1#2D6#
###########""",
        'shortest_length': 6,
        'max_score': 54,
        'name': 'Teleport Fest (11×6, many portals)'
    },

    'score_detour': {
        'maze': """#########
#S..E...#
#1##.####
#2999####
#########""",
        'shortest_length': 3,
        'max_score': 30,
        'name': 'Snacks for Friends (short path or snack detour)'
    },

    'dead_end': {
        'maze': """#######
#S.##E#
#.##..#
#....##
#######""",
        'shortest_length': 8,
        'max_score': 0,
        'name': 'A Wrong Turn (7x5)'
    },

    'zero_points': {
        'maze': """#####
#S.E#
#####""",
        'shortest_length': 2,
        'max_score': 0,
        'name': 'Zero Points (5x3)'
    },

    'teleporter_trap': {
        'maze': """#######
#S.AE##
#######
###A.##
#######""",
        'shortest_length': None,
        'max_score': 0,
        'name': 'Portal Dead End (7x5)'
    },

    'two_pairs': {
        'maze': """#########
#SB.AE###
#B..A####
#########""",
        'shortest_length': 5,
        'max_score': 0,
        'name': 'Two Portal Pairs (9x4)'
    },

    'open_field': {
        'maze': """S1.
.2.
..E""",
        'shortest_length': 4,
        'max_score': 3,
        'name': 'Open Field (3x3, no border walls)'
    },

    'labyrinth_xl': {
        'maze': """########################
#S1A2#34#5B6#798#9D0#E##
#1#2##3#4#25#6##7#8##9##
#A9#8#7#6#5#4#3#2#1#02##
#2#3##4#5#26#7##8#9##1##
#3#4##5#63#7#8##9#1##2##
#9#8##7#6##5#4##3#2##1##
#C1D#2#3##4053625728#9##
#9#1#2##3#4#5##6#7#8#B##
#5#4#3##2#1#0##9#8#7##6#
#6#5#4##3#211#00#938##7#
#1#2##3#4##5#6##7#8##9##
#9#C##7#6##5#4##3#2##1##
########################""",
        'shortest_length': 38,
        'max_score': 216,
        'name': 'Labyrinth XL (24x14)'
    }
}

DELTA = {
    'R': (1, 0),
    'L': (-1, 0),
    'U': (0, -1),
    'D': (0, 1)
}


def load_maze_from_string(s):
    """Convert a string maze to a rectangular 2D list."""
    lines = s.strip('\r\n').splitlines()
    if not lines or not lines[0] or any(len(line) != len(lines[0]) for line in lines):
        raise ValueError("Maze rows must all have the same length")
    rect_lines = [list(line) for line in lines]
    return rect_lines


def get_test_maze(maze_name):
    """Get a test maze by name."""
    if maze_name not in TEST_MAZES:
        raise ValueError(f"Unknown maze: {maze_name}")
    
    data = TEST_MAZES[maze_name]
    maze = load_maze_from_string(data['maze'])
    return maze, data


def validate_path(maze, start, end, teleport_info, path):
    if not isinstance(path, list) or any(not isinstance(move, str) for move in path):
        raise ValueError("The path must be a list of direction strings: R, L, U, D")
    if not path:
        return {
            'valid': start == end,
            'reached_end': start == end,
            'length': 0,
            'score': 0,
            'error': None if start == end else "Empty path"
        }
    
    height = len(maze)
    width = len(maze[0])
    visited = set([tuple(start)])
    pos = start
    score = 0
    
    for i, direction in enumerate(path):
        if pos == end:
            return {
                'valid': False,
                'reached_end': True,
                'length': i,
                'score': score,
                'error': "The path must stop when it reaches E; extra moves were returned"
            }
        if direction not in DELTA:
            return {
                'valid': False,
                'reached_end': False,
                'length': i,
                'score': score,
                'error': f"Invalid direction '{direction}' at step {i}"
            }
        
        dx, dy = DELTA[direction]
        x, y = pos
        next_x, next_y = x + dx, y + dy
        
        # Check bounds
        if not (0 <= next_y < height and 0 <= next_x < width):
            return {
                'valid': False,
                'reached_end': False,
                'length': i,
                'score': score,
                'error': f"Move out of bounds at step {i}"
            }
        
        # Check wall
        if maze[next_y][next_x] == '#':
            return {
                'valid': False,
                'reached_end': False,
                'length': i,
                'score': score,
                'error': f"Hit wall at step {i}"
            }
        
        # Check the entered cell before applying a teleporter.
        entry_pos = [next_x, next_y]
        if tuple(entry_pos) in visited:
            return {
                'valid': False,
                'reached_end': False,
                'length': i,
                'score': score,
                'error': f"Revisited cell {entry_pos} at step {i}"
            }

        # Apply teleporter
        final_pos = entry_pos
        for pair in teleport_info:
            if final_pos in pair[1:]:
                final_pos = pair[2] if final_pos == pair[1] else pair[1]
                break
        
        # Check revisit
        if tuple(final_pos) in visited:
            return {
                'valid': False,
                'reached_end': False,
                'length': i,
                'score': score,
                'error': f"Revisited cell {final_pos} at step {i}"
            }
        
        visited.add(tuple(entry_pos))
        visited.add(tuple(final_pos))
        
        # Update score
        fx, fy = final_pos
        cell = maze[fy][fx]
        if cell.isdigit():
            score += int(cell)
        
        pos = final_pos

    reached_end = (tuple(pos) == tuple(end))

    return {
        'valid': reached_end,
        'reached_end': reached_end,
        'length': len(path),
        'score': score,
        'error': None if reached_end else f"Path ends at {pos}, not at goal {end}"
    }

def evaluate_result(maze, start, end, teleport_info, result, mode, maze_data):
    """Check the return value and path against the selected test goal."""
    if not isinstance(result, tuple) or len(result) != 3:
        raise ValueError("Return a tuple (found, path, value)")
    found, path, value = result
    if not isinstance(found, bool):
        raise ValueError("found must be True or False")
    validation = validate_path(maze, start, end, teleport_info, path)
    expected_path = maze_data['shortest_length'] is not None
    actual_value = validation['length'] if mode == 'shortest' else validation['score']
    expected_value = maze_data['shortest_length' if mode == 'shortest' else 'max_score']
    metric = 'moves' if mode == 'shortest' else 'points'

    if not found:
        empty_value = None if mode == 'shortest' else 0
        if path or value != empty_value or (mode == 'max_score' and type(value) is not int):
            title = 'Wrong Result'
            message = f"No path must return (False, [], {empty_value!r})."
        elif expected_path:
            title = 'Wrong Result'
            message = "This map has a path. Check whether you explore every legal branch."
        else:
            title = 'Correct'
            message = "Correct: no path exists on this map."
    elif not validation['valid']:
        title = 'Invalid Path'
        message = validation['error']
    elif type(value) is not int or value != actual_value:
        title = 'Wrong Result'
        message = f"The path has {actual_value} {metric}, but your function returned {value!r}."
    elif not expected_path:
        title = 'Wrong Result'
        message = "This map should have no path. Check your parser and teleporter rules."
    elif actual_value != expected_value:
        title = 'Not Optimal'
        message = f"Valid path: {actual_value} {metric}; the best result is {expected_value}. Try the other branches."
    else:
        title = 'Correct'
        message = f"Correct: {actual_value} {metric}."

    return {'title': title, 'message': message, 'path': path, 'validation': validation}


def apply_move(pos, direction, maze, teleport_info):
    """
    Apply a single move and return new position.
    Returns None if move is invalid.
    """
    if direction not in DELTA:
        return None
    
    dx, dy = DELTA[direction]
    x, y = pos
    nx, ny = x + dx, y + dy
    
    height = len(maze)
    width = len(maze[0])
    
    if not (0 <= ny < height and 0 <= nx < width):
        return None
    
    if maze[ny][nx] == '#':
        return None
    
    final_pos = [nx, ny]
    for pair in teleport_info:
        if final_pos in pair[1:]:
            final_pos = pair[2] if final_pos == pair[1] else pair[1]
            break
    
    return final_pos
