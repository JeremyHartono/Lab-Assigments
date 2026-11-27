# =========================================================================================================
# COMP 1023 - Introduction to Python Programming
# Lab 4 (Branching) - Pokémon Statistics Calculator
# =========================================================================================================
#
# Three tasks are to be implemented:
#  - Task 1: HP Condition
#  - Task 2: Type Matchup Conversion
#  - Task 3: Damage Calculator
#
# Notes:
#  - Only edit on this file. Do not make edit only other files.
#  - Do not rename this file. Or else the console and GUI will not work.
#  - No loops are required.
#  - No external libraries are required (or allowed).
# =========================================================================================================

# =========================================================================================================
# Task 1: HP Condition
# =========================================================================================================
# Parameters:
#  - hp (integer): the current HP of the Pokemon
#  - max_hp (integer): the maximum HP of the Pokemon
#
# TODO:
#  1. Calculate the percentage of remaining HP by dividing hp by max_hp
#  2. Set condition to the respective condition:
#      - Percentage > 50% -> "GREEN"
#      - Percentage > 20% -> "YELLOW"
#      - Percentage > 0% -> "RED"
#      - Or else -> "FAINT"
#
# =========================================================================================================


def task1(hp, max_hp):  #!!! DO NOT CHANGE THIS LINE !!!
    condition = ""  #!!! DO NOT CHANGE THIS LINE !!!

    # TODO: Implement Task 1 below.
    if hp / max_hp > 0.50: #this is if hp is more than 50%
        condition = "GREEN"
    elif hp / max_hp > 0.20: #this is if hp is more than 20%
        condition = "YELLOW"
    elif hp / max_hp > 0: #this is if hp is more than 0%
        condition = "RED"
    else:
        condition = "FAINT" #this means your character died because 0% HP
    # Task 1 ends here
    return condition  #!!! DO NOT CHANGE THIS LINE !!!


# =========================================================================================================
# Task 2: Type Matchup Conversion
# =========================================================================================================
# Parameters:
#  - attacking_type (string): the type of the attacking move
#  - defending_type (string): the type of the defending pokemon
#
# TODO:
# Do the mapping listed below:
#  - "NORMAL" attacks on "GHOST" -> 0.0
#  - "FIRE" attacks on "FIRE" or "WATER" -> 0.5
#  - "FIRE" attacks on "GRASS" -> 2.0
#  - "WATER" attacks on "FIRE" -> 2.0
#  - "WATER" attacks on "WATER" or "GRASS" -> 0.5
#  - "GRASS" attacks on "WATER" -> 2.0
#  - "GRASS" attacks on "FIRE" or "GRASS" -> 0.5
#  - "ELECTRIC" attacks on "WATER" -> 2.0
#  - "ELECTRIC" attacks on "GRASS" -> 0.5
#  - "GHOST" attacks on "NORMAL" -> 0.0
#  - Anything else -> 1.0
# =========================================================================================================


def task2(attacking_type, defending_type):  #!!! DO NOT CHANGE THIS LINE !!!
    damage_multiple = 1.0  #!!! DO NOT CHANGE THIS LINE !!!

    # TODO: Implement Task 2 below.
    match attacking_type:
        case "NORMAL" if defending_type == "GHOST": #normal attack ghost
            damage_multiple = 0.0
        case "FIRE" if defending_type == "FIRE" or defending_type == "WATER": #fire attacking fire or water
            damage_multiple = 0.5
        case "FIRE" if defending_type == "GRASS": #fire attacking grass
            damage_multiple = 2.0
        case "WATER" if defending_type == "FIRE": #water attacking fire
            damage_multiple = 2.0
        case "WATER" if defending_type == "WATER" or defending_type == "GRASS": #water attacking water or grass
            damage_multiple = 0.5
        case "GRASS" if defending_type == "WATER": #grass attacking water
            damage_multiple = 2.0
        case "GRASS" if defending_type == "FIRE" or defending_type == "GRASS": #grass attacking fire or grass
            damage_multiple = 0.5
        case "ELECTRIC" if defending_type == "WATER": #electric attacking water
            damage_multiple = 2.0
        case "ELECTRIC" if defending_type == "GRASS": #electric attacking grass
            damage_multiple = 0.5
        case "GHOST" if defending_type == "NORMAL": #ghost attacking normal
            damage_multiple = 0.0
        case _:     #other cases
            damage_multiple = 1.0  
    # Task 2 ends here
    return damage_multiple  #!!! DO NOT CHANGE THIS LINE !!!


# =========================================================================================================
# Task 3: Damage Calculator
# =========================================================================================================
# Parameters:
#  - base_damage (float): The base damage of the attack
#  - random_value (float):
#      * A random value used to determine missed and critical hits.
#      * Range: [0.0, 1.0]
#  - accuracy (float):
#      * A percentage value that determines their chance to hit.
#      * Range: [0.0, 1.0].
#      * Example: accuracy = 0.80 means that there is a 80% chance to hit (or a 20% chance to miss).
#  - critical_rate (float):
#      * A percentage value that determines their chance to have a critical hit.
#      * Range: [0.0, 1.0].
#      * Example: accuracy = 0.125 means that there is a 12.5% chance to have a critical hit.
#  - damage_multiple (float): The damage multiple which you have calculated in Task 2.
#
# TODO:
#  1. Check if the attack has no effect (damage_multiple == 0.0).
#     If damage_multiple == 0.0,
#      - Set final_damage to 0
#      - Set message to "NO EFFECT"
#      - The remaining steps should be skipped
#  2. Check if the attack is a missed attack.
#    If random_value > accuracy,
#      - Set final_damage to 0
#      - Set message to "MISSED"
#      - The remaining steps should be skipped
#  3. Check if the attack is a critical hit. If random_value <= critical_rate,
#      - Multiply base damage by 1.5
#      - Set is_critical to True
#  4. Determine the message to be displayed:
#      - damage_multiple == 2.0 -> Set message to "SUPER EFFECTIVE ATTACK"
#      - damage_multiple == 1.0 -> Set message to "NORMAL ATTACK"
#      - damage_multiple == 0.5 -> Set message to "NOT VERY EFFECTIVE ATTACK"
#  5. Calculate the final damage and store it in final_damage.
#      - Multiply the damage by the damage_multiple
#
# Note:
#  - The code should follow above checking order.
#  - Beware of spellings
#  - Only ONE message per attack
#    e.g. An attack cannot result in both MISSED and NORMAL ATTACK messages.
#         If the miss condition is met, the message must be MISSED because the miss check occurs first in
#         the sequence.
# =========================================================================================================


def task3(
    base_damage, random_value, accuracy, critical_rate, damage_multiple
):  #!!! DO NOT CHANGE THIS LINE !!!
    final_damage:float = 0  #!!! DO NOT CHANGE THIS LINE !!!
    message:str = ""  #!!! DO NOT CHANGE THIS LINE !!!
    is_critical:bool = False  #!!! DO NOT CHANGE THIS LINE !!!

    # TODO: Implement Task 3 below.
    if damage_multiple == 0.0:  #this is float
        final_damage = 0
        message = "NO EFFECT"
    elif random_value > accuracy:
        final_damage = 0
        message = "MISSED"
    else:
        if random_value <= critical_rate:
            base_damage = base_damage * 1.5
            is_critical = True

        match damage_multiple:
            case 2.0:
                message = "SUPER EFFECTIVE ATTACK"
            case 1.0:
                message = "NORMAL ATTACK"
            case 0.5:
                message = "NOT VERY EFFECTIVE ATTACK"

        final_damage = base_damage * damage_multiple 
    # Task 3 ends here
    return final_damage, message, is_critical  #!!! DO NOT CHANGE THIS LINE !!!
