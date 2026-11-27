"""
COMP 1023 Lab 8: Maze Pathfinding
Student Implementation File

Instructions:
- Complete Tasks 0-3 by filling the TODO blocks below
- Replace each raise NotImplementedError(...) line with your implementation
- Fill the remaining pass placeholders, then save the file
- DO NOT modify function signatures
- You may add helper functions if needed
- Run maze_checks.py and choose a task number, or -1 for all tasks
- Run maze_tester.py for the GUI after completing Task 1
"""

# Direction for reference
DIRECTIONS = ['R', 'L', 'U', 'D']
DELTA = [[1, 0], [-1, 0], [0, -1], [0, 1]]

def count_stair_ways(remaining_steps):
    """
    Task 0: Independent recursion warm-up. This function is not used by the maze.

    Parameter:
        remaining_steps: integer number of stairs left; start with 0 to 20.
        Each move climbs 1 or 2 stairs. Recursive calls may go below zero.

    Returns:
        An integer: the number of move sequences that finish exactly.
        Return 1 for zero steps (a complete plan), and 0 for negative steps.

    Examples:
        count_stair_ways(0) returns 1.
        count_stair_ways(3) returns 3: 1+1+1, 1+2, or 2+1.

    Use recursion to combine the two possible first moves.

    """
    if remaining_steps == 0:
        return 1
    if remaining_steps < 0:
        return 0
    return count_stair_ways(remaining_steps - 1) + count_stair_ways(remaining_steps - 2)


def parse_maze(maze):
    """
    Task 1: Find the start, goal, and teleporter pairs.

    Parameter:
        maze: rectangular 2D list of single-character strings.
        There is one S and one E. Every other uppercase letter occurs twice.
        You do not need to handle missing or extra teleporter endpoints.

    Returns:
        A tuple (start, end, teleport_info).
        start, end: [x, y] lists, where x is the column and y is the row.
        teleport_info: a list of lists such as [['A', [3, 1], [1, 3]]].
        When there are no teleporters, return an empty list for teleport_info.
        Pair order and endpoint order do not matter. Do not change the maze list.

    Example:
        maze = [list(row) for row in
                ['#####', '#S1A#', '#2#3#', '#A4E#', '#####']]
        Return ([1, 1], [3, 3], [['A', [3, 1], [1, 3]]]).
    """
    # TODO: Implement this function
    start = None
    end = None
    teleporters = {}


    for y, row in enumerate(maze):
        for x, char in enumerate(row):
            if char == "S":
                start = [x, y]
            elif char == "E":
                end = [x, y]

            elif char.isalpha() and char not in ("S", "E", "s", "e"):
                if char not in teleporters:
                    teleporters[char] = []
                teleporters[char].append([x, y])


    teleport_info = []
    for letter in teleporters:
        position = teleporters[letter]
        teleport_info.append([letter, position[0], position[1]])

    return start, end, teleport_info


def dfs_helper_shortest(maze, end, teleport_info, height, width, current_pos, current_path, visited):
    """
    Task 2: Use recursive DFS and backtracking to find the shortest path.

    Parameters:
        maze: 2D list of characters; do not change it.
        end: goal position [x, y].
        teleport_info: pairs from Task 1, e.g. [['A', [3, 1], [1, 3]]].
        height, width: number of rows and columns.
        current_pos: current [x, y] position, after any teleport.
        current_path: direction strings from S to current_pos, e.g. ['R'].
        visited: [x, y] lists used by this branch, including S and both
                 endpoints of every teleporter used.

    Returns:
        A full path from S to E with the fewest moves through this branch.
        At E, return a copy of current_path. Return [] if no path reaches E.
        If paths tie, either is acceptable.
        Restore current_path and visited before returning to the caller.

    Example:
        On the Medium map, starting at S with current_path=[] and
        visited=[start], one shortest result is ['R', 'R', 'R', 'R'].
        The provided caller converts this into (True, path, 4).
    """

    # Base case: in this branch, we have reached the end position
    # this path is apparently the best path found in this branch
    if current_pos == end:
        return current_path[:]

    best_path = []
    
    """
    Try directions in the defined order: Right, Left, Up, Down.
    For each direction we calculate the next position, validate it, and recursively search from there
    We keep track of the shortest (best) path found across all directions
    """
    for direction in DIRECTIONS:
        # Initialize next_pos to store the next position as an [x, y] list
        next_pos = None

        # Retrieve the column and row changes for the current direction
        delta = DELTA[DIRECTIONS.index(direction)]

        # TODO: Calculate next_pos using delta
        # ------- Modify the line below -------
        next_pos = [current_pos[0] + delta[0], current_pos[1] + delta[1]]
        
        # ------- Modify the line above -------

        # TODO: Validate if next_pos is within bounds, not a wall, and not visited
        # ------- Modify the line below -------
        
        if not ( 0 <= next_pos[0] < width and 0 <= next_pos[1] < height):
            continue

        if maze[next_pos[1]][next_pos[0]] == "#":
            continue

        if next_pos in visited:
            continue
        
        # ------- Modify the line above -------

        # TODO: If next_pos is a teleporter, set final_pos to its pair; otherwise use next_pos.
        # ------- Modify the line below -------
        final_pos = next_pos
        teleported = False
        for t_info in teleport_info: 
            label, p1, p2 = t_info
            if next_pos == p1:
                final_pos = p2
                teleported = True
                break

            elif next_pos == p2:
                final_pos = p1
                teleported = True
                break

        if teleported and final_pos in visited:
            continue
            
        # ------- Modify the line above ---------

        # TODO: Mark next_pos and, if teleported, final_pos as visited; append the direction.
        # ------- Modify the line below -------
        visited.append(next_pos)
        if teleported:
            visited.append(final_pos)
        current_path.append(direction)
        # ------- Modify the line above -------

        # Recursively call the helper function to search from the arrival position
        path = dfs_helper_shortest(maze, end, teleport_info, height, width, 
                                   final_pos, current_path, visited)
        
        # Check if the recursive call returned a valid path to the end
        if path:
            # Check if best_path is empty or if the new path is shorter than the current best_path
            if (not best_path) or (len(path) < len(best_path)):
                # Update best_path to the new shortest path found
                best_path = path

        # TODO: Backtrack - pop final_pos from visited if teleported, then pop next_pos from visited.
        #       Also pop last move from current_path.
        # ------- Modify the line below -------
        if teleported:
            visited.pop()
        visited.pop()
        current_path.pop()

        # ------- Modify the line above -------

    return best_path

def dfs_helper_max_score(maze, end, teleport_info, height, width,current_pos, current_path, current_score, visited):
    """
    Task 3: Use recursive DFS and backtracking to find the highest score.

    Parameters:
        maze: 2D list of characters; do not change it.
        end: goal position [x, y].
        teleport_info: pairs from Task 1, e.g. [['A', [3, 1], [1, 3]]].
        height, width: number of rows and columns.
        current_pos: current [x, y] position, after any teleport.
        current_path: direction strings from S to current_pos.
        current_score: integer sum of digit cells entered so far.
        visited: [x, y] lists used by this branch, including S and both
                 endpoints of every teleporter used.

    Returns:
        A tuple (best_path, max_score). best_path is a full path from S
        to E; max_score is its total score, including current_score.
        At E, return (current_path[:], current_score) and stop that path.
        Return ([], 0) if no path reaches E. A valid zero-score path
        must still be kept. If scores tie, either path is acceptable.
        Restore current_path and visited before returning to the caller.

    Example:
        On the Medium map, one result from S is (['R', 'R', 'R', 'R'], 5).
        The provided caller converts this into (True, path, 5).
    """

    # TODO: Handle the base case of this function
    # ------- Modify the line below -------
    if current_pos == end:
        return current_path[:], current_score
    # ------- Modify the line above -------

    best_path = []
    max_score = float('-inf')
    
    """
    Try directions in the defined order: Right, Left, Up, Down.
    For each direction we calculate the next position, validate it, and recursively search from there
    We keep track of the maximum score (best) path found across all directions
    """
    for direction in DIRECTIONS:
        # TODO: Calculate next_pos and final_pos; reject out-of-bounds, wall, or visited next_pos.
        # ------- Modify the line below -------
        next_pos = None
        delta = DELTA[DIRECTIONS.index(direction)]
        next_pos = [current_pos[0] + delta[0], current_pos[1] + delta[1]]

        if not (0 <= next_pos[0] < width and 0 <= next_pos[1] < height):
            continue

        if maze[next_pos[1]][next_pos[0]] == "#":
            continue

        if next_pos in visited:
            continue
        # ------- Modify the line above -------

        # TODO: Mark both teleporter cells when needed, update score, and recurse from final_pos.
        # ------- Modify the line below -------
        final_pos = next_pos
        teleported = False
        for t_info in teleport_info:
            label, p1, p2 = t_info
            if next_pos == p1:
                final_pos = p2
                teleported = True
                break

            elif next_pos == p2:
                final_pos = p1
                teleported = True
                break

        if teleported and final_pos in visited:
            continue

        cell_char = maze[final_pos[1]][final_pos[0]]
        score_gain = int(cell_char) if cell_char.isdigit() else 0

        visited.append(next_pos)
        if teleported:
            visited.append(final_pos)
        current_path.append(direction)

        path, score =   dfs_helper_max_score(maze, end, teleport_info, height, width, final_pos, current_path, current_score + score_gain, visited)


        # ------- Modify the line above -------

        # TODO: Update the best result and undo every path/visited change.
        # ------- Modify the line below -------
        if path and (max_score == float('-inf') or score > max_score):
            max_score = score 
            best_path = path

        if teleported:
            visited.pop()
        visited.pop()
        current_path.pop()

    
    if max_score == float('-inf'):
            return [], 0
        # ------- Modify the line above -------

    return best_path, max_score

def find_shortest_path_dfs(maze, start, end, teleport_info):
    '''
    Utilize your implemented function to find the shortest path from start to end.
    Already implemented, no need to modify.
    '''
    
    height = len(maze)
    width = len(maze[0])
    
    initial_visited = [start]
    best_solution = dfs_helper_shortest(maze, end, teleport_info, height, width,
                                        start, [], initial_visited)

    if best_solution:
        return (True, best_solution, len(best_solution))
    else:
        return (False, [], None)

def find_max_score_path(maze, start, end, teleport_info):
    '''
    Utilize your implemented function to find the maximum score path from start to end.
    Already implemented, no need to modify.
    '''

    height = len(maze)
    width = len(maze[0])
    
    initial_visited = [start]
    best_solution, max_score = dfs_helper_max_score(maze, end, teleport_info, height, width,
                                                    start, [], 0, initial_visited)
    
    found = bool(best_solution)
    return (found, best_solution, max_score)
