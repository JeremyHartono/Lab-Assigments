# =========================================================================================================
# COMP 1023 - Introduction to Python Programming
# Lab 7 (Functions) - Mickey's Music Adventure
# =========================================================================================================
#
# In this lab, you will practice writing and using Python functions.
# You are helping Mickey Mouse recover scattered music sheets in an outdoor park!
# You will have to implement the tasks below to determine whether 
# Mickey can collect the scattered music sheets without stepping into a puddle.
#
# Three tasks are to be implemented:
#  - Task 1: Calculate the coordinates of Mickey after taking his next step in the park.
#  - Task 2: Assess the content of the tile Mickey steps on.
#  - Task 3: Simulate Mickey's path and generate a final report.
#
# Notes: 
#  - Only edit on this file. Do not make edits to other files.
#  - Do not rename this file. Or else the console and GUI will not work.  
#  - Do not add input() calls inside the task functions.
#  - Do not print inside the task functions.
#  - Do not modify any of the function parameters directly.
#    Store any changes in new variables and return new values instead.
# =========================================================================================================

# Grid Legend:
# 0 = Empty Tile
# 1 = Wall / Barricade
# 2 = Music Sheet
# 3 = Puddle

# =========================================================================================================
# Task 1: Calculate the Next Step
# =========================================================================================================
# Parameters: 
#  - current_pos (list[int]): Mickey's current coordinates, formatted as [row, column].
#    It is an Empty tile in the Task 1 test cases, but may be a Music Sheet tile when called from simulate_path.
#  - direction (str): The direction he wants to move. Valid inputs are "N", "S", "E", and "W".
#  - grid (list[list[int]]): The 2D floor plan of the park.
#
# Note: Do not modify any of the function parameters directly. Return new values instead.
#
# TODO:
#  1. Extract the current row and column from current_pos.
#  2. Calculate the intended destination based on the direction:
#       - "N" -> North (Up, row - 1)
#       - "S" -> South (Down, row + 1)
#       - "E" -> East (Right, col + 1)
#       - "W" -> West (Left, col - 1)
#  3. Perform a bounds check. If out of bounds, return a new list with the original coordinates.
#  4. Perform a wall check. If the new grid value is 1, return a new list with the original coordinates.
#  5. Return the new [row, column] as a list if the move is valid.
# =========================================================================================================

def calculate_next_step(current_pos: list[int], direction: str, grid: list[list[int]]) -> list[int]:
    # TODO: Implement Task 1 below.
    row, col = [current_pos[0], current_pos[1]]
    move_row, move_col = row, col

    match direction:
        case "N":
            move_row -= 1
        case "S":
            move_row += 1
        case "E":
            move_col += 1
        case "W":
            move_col -= 1

    num_rows = len(grid)
    num_cols = len(grid[0])
    if (move_row < 0 or move_row >= num_rows) or (move_col < 0 or move_col >= num_cols):
        return [row, col] #to limit the grid so that mickey won't go outside of the grid

    if grid[move_row][move_col] == 1:
        return [row, col]

    return[move_row, move_col]       


    # Task 1 ends here

# =========================================================================================================
# Task 2: Assess Tile
# =========================================================================================================
# Parameters: 
#  - pos (list[int]): The position to assess on the floor plan, formatted as [row, column].
#  - grid (list[list[int]]): The 2D floor plan of the park.
#
# Note: Do not modify any of the function parameters directly. Return new values instead.
#
# TODO:
#  1. Extract the row and column from the pos list.
#  2. Look up the integer value on the grid at that row and column.
#  3. Return a string based on the value:
#       - 1 -> "Wall"
#       - 2 -> "Music Sheet"
#       - 3 -> "Puddle"
#       - 0 -> "Empty"
# =========================================================================================================

def assess_tile(pos: list[int], grid: list[list[int]]) -> str:
    # TODO: Implement Task 2 below.
    row, col = [pos[0], pos[1]]

    if grid[row][col] == 1:
        return "Wall"
            
    elif grid[row][col] == 2:
        return "Music Sheet"
            
    elif grid[row][col] == 3:
        return "Puddle"
            
    elif grid[row][col] == 0:
        return "Empty"

    

    # Task 2 ends here

# =========================================================================================================
# Task 3: Simulate Path
# =========================================================================================================
# Parameters: 
#  - start_pos (list[int]): Mickey's starting coordinates on an Empty tile, formatted as [row, column].
#  - moves (list[str]): A sequence of direction strings representing the path.
#  - grid (list[list[int]]): The 2D floor plan of the park.
#
# Note: Do not modify any of the function parameters directly. Return new values instead.
#
# TODO:
#  1. Create a local copy of start_pos to avoid modifying the original list.
#  2. Initialize variables to track steps taken, music sheets collected, a default status string, 
#     and a list of collected music-sheet coordinates.
#  3. Loop through every direction string in the moves list:
#       a. Increase the step counter by 1. Blocked moves also count as steps.
#       b. Update current_pos using calculate_next_step.
#       c. Evaluate the new location using assess_tile.
#       d. If "Puddle": update the status string to indicate he stepped into a puddle at the current step number and break the loop.
#       e. If "Music Sheet": check if the current location is in your collected music-sheet list. 
#          If not, add it and increment the sheet counter.
#  4. Return a list of 4 formatted strings containing the final report (see the lab page for the exact format).
# =========================================================================================================

def simulate_path(start_pos: list[int], moves: list[str], grid: list[list[int]]) -> list[str]:
    # TODO: Implement Task 3 below.
    current_pos = [start_pos[0], start_pos[1]]
    steps_taken = 0
    sheets_collected = 0
    status = "Mickey finishes his path successfully!"
    collected_sheet_locations = []

    for move in moves:
        steps_taken += 1
        current_pos = calculate_next_step(current_pos, move, grid)

        tile = assess_tile(current_pos, grid)
        if tile == "Puddle":
            status = f"Mickey stepped into a puddle at step {steps_taken}!"
            break

        elif tile == "Music Sheet" and current_pos not in collected_sheet_locations:
            collected_sheet_locations.append([current_pos[0], current_pos[1]])
            sheets_collected += 1
            





    return [
        "=== MICKEY'S MUSIC ADVENTURE REPORT ===",
        f"Final Position: [{current_pos[0]}, {current_pos[1]}]",
        f"Music Sheets Collected: {sheets_collected}",
        f"Status: {status}"
    ]
    # Task 3 ends here
