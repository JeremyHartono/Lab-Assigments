# student_code.py

# Available actions:
# 'R' - Move right
# 'L' - Move left  
# 'U' - Move up
# 'D' - Move down


# width,height = 5,5 # Example width and height, will be replaced with actual values as needed

def solve_level_one():
    """
    Level 1: Linear Traversal 
    
    
    Returns: A string containing movement actions like "RRRR"
    
    Strategy: Move right across the single row to visit all positions
    """
    actions = "" # this is the string containing all the movements of the hunter
                 # We will use this string to check the correctness of your code
    
    # --- TODO below ---
    # Hint: When the hunter starts, you're already at the first position (index 0)
    # You need to use a for loop to move.
    # Add the actions to the "actions" string 
    # Only use Move Right action: 'R'
    # to add a single "move right action" to the string, you can use actions = actions + "R"
    # assume that "width" and "height" variables are automatically filled out with the 
    # "width" and the "height" of the map by main_game.py. You can use it/them here.
    # ~5 lines of code should be sufficient.
    for i in range(0, width - 1):
            actions = actions + 'R'

    # --- TODO above ---

    return actions  # return the resulting actions to main_game.py. Don't modify this line



def solve_level_two():
    """
    Level 2: S-Pattern Traversal 
    
    Returns: A string containing movement actions like "RRRRRDLLLLDRRRR"
    
    Strategy: Alternate between right and left movement for each row
    """
    actions = ""

    # --- TODO below ---  
    # Hint: You'll need nested loops and conditional logic
    # Add the actions to the "actions" string 
    # Three possible actions: 'R', 'L', 'D' will be needed.
    # assume that "width" and "height" variables are automatically filled out with the 
    # "width" and the "height" of the map by main_game.py. You can use it/them here.
    # ~15 lines of code should be sufficient.
    for column in range(height):
        if column % 2 == 0:
             direction = 'R'
        else:
             direction = 'L'
        for row in range(0, width - 1):
              actions += direction
        if column == height - 1:
            break
        else:
            actions += 'D'
        


    # --- TODO above ---

    return actions # return the resulting actions to main_game.py. Don't modify this line



def solve_level_three():
    """
    Level 3: Spiral Traversal  (Advanced)
    
    Returns: A string containing movement actions in a spiral pattern
    
    Strategy: Process spiral layers from outside to inside using direction tracking
    """
    actions = ""

    # --- TODO below ---    
    # Hint, you'll need to manage boundaries and directions carefully. while loops might be useful.
    # assume that "width" and "height" variables are automatically filled out with the 
    # "width" and the "height" of the map by main_game.py. You can use it/them here.
    # about 30-40 lines of code should be sufficient.
    # Initialize boundaries for the spiral
    top_row = 0
    bottom_row = height - 1
    left_col = 0
    right_col = width - 1

    # Keep track of the hunter's current coordinate
    current_row, current_col = 0, 0

    while top_row <= bottom_row and left_col <= right_col:
        # 1. Move Right to right_col
        while current_col < right_col:
            actions += 'R'
            current_col += 1
        top_row += 1

        # 2. Move Down to bottom_row
        while current_row < bottom_row:
            actions += 'D'
            current_row += 1
        right_col -= 1

        # 3. Move Left to left_col (only if there are rows remaining)
        if top_row <= bottom_row:
            while current_col > left_col:
                actions += 'L'
                current_col -= 1
            bottom_row -= 1

        # 4. Move Up to top_row (only if there are columns remaining)
        if left_col <= right_col:
            while current_row > top_row:
                actions += 'U'
                current_row -= 1
            left_col += 1
         

    # --- TODO above ---

    return actions # return the resulting actions to main_game.py. Don't modify this line