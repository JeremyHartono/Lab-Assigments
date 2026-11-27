"""

This module contains functions to load and process the review data.

"""

import json
import pandas as pd


def load_reviews(path: str) -> pd.DataFrame:
    """
    Loads reviews for a course from a specific JSON file.

    :param path: the path to the JSON file
    :return: a pandas DataFrame containing the reviews
    """

    # Open the JSON file
    with open(path) as file:
        # Load the JSON file as an object
        json_object = json.load(file)
        # Extract the reviews from the JSON object: we don't need the other data
        review_objects = json_object["reviews"]
        # Convert the reviews to a pandas DataFrame
        review_data_frame = pd.DataFrame(review_objects)

        return review_data_frame


def parse_semester_string(semester_string: str) -> int:
    """
    Parses a semester string into a semester number.

    Please refer to the webpage for the specification of this function.

    :param semester_string: the semester string to parse
    :return: the semester number
    """

    # TODO 1.1 Begin
    year_part, term = semester_string.split(" ")
    start_year = int(year_part[:4])
    term_offsets = {'Fall': 0, 'Winter': 1, 'Spring': 2, 'Summer': 3}

    return (start_year * 4) + term_offsets[term]

    # TODO 1.1 End


def format_semester_number(semester_number: int) -> str:
    """
    Formats a semester number into a semester string. This function does exactly the opposite of parse_semester_string.

    Please refer to the webpage for the specification of this function.

    :param semester_number: the semester number to format
    :return: the semester string
    """

    # TODO 1.2 Begin
    start_year = semester_number // 4
    end_year = (start_year + 1) % 100
    terms = semester_number % 4
    term_offsets = {0: 'Fall', 1: 'Winter', 2: 'Spring', 3: 'Summer'}

    return f'{start_year}-{end_year:02d} {term_offsets[terms]}'
    # TODO 1.2 End


def process_data(reviews: pd.DataFrame):
    """
    Processes the review data.

    This function performs the following operations:

    1. Applies the `parse_semester_string` function to the `semester` column. So that the semester column contains
    semester numbers.

    2. Explodes the `instructors` column. So that each row contains only one instructor.

    3. Extracts the instructor name from the `instructors` column and stores it in a new column called
    `instructor_name`.

    4. Filters out rows where the `instructors` column is N/A. This is necessary because some reviews don't have
    instructors.

    5. Drops the `instructors` column.

    6. Keeps only the top 6 instructors with the most reviews. Because the plot will be too crowded if we keep all
    instructors.

    7. Calculates the overall rating score for each review. The overall rating score is the average of the content,
    teaching, grading, and workload ratings.

    8. Sorts the reviews by semester.

    9. Groups the reviews by semester and instructor name, and calculates the mean of the ratings.

    10. Sets the semester as the index. This is necessary for the plot to work correctly (index acts as x-values).

    :param reviews: the reviews to process
    :return: the processed reviews
    """

    # TODO 2.1 Begin
    # Parse the semester strings into semester numbers.
    reviews['semester'] = reviews['semester'].apply(parse_semester_string)
    # TODO 2.1 End

    # TODO 2.2 Begin
    # Explode the instructors column
    reviews = reviews.explode('instructors')
    # TODO 2.2 End

    # Filter out rows where the instructors column is N/A
    # This is necessary because some reviews don't have instructors
    reviews = reviews[reviews['instructors'].notna()]

    # TODO 2.3 Begin
    # Extract the instructor name from the instructor column
    # Drop the instructors column
    reviews['instructor_name'] = reviews['instructors'].apply(lambda instructor: instructor['name'])
    reviews = reviews.drop(columns=['instructors'])
    # TODO 2.3 End

    # Keep only the top 6 instructors with the most reviews
    top_instructors = reviews['instructor_name'].value_counts().head(6).index
    reviews = reviews[reviews['instructor_name'].isin(top_instructors)]

    # Calculate the rating score for each review
    reviews['overall_rating'] = reviews[[
        'rating_content',
        'rating_teaching',
        'rating_grading',
        'rating_workload',
    ]].mean(axis=1)

    # Sort the reviews by semester
    reviews.sort_values(by=['semester'], inplace=True)

    # Group the reviews by semester and instructor name, and calculate the mean of the ratings
    reviews = reviews.groupby(['semester', 'instructor_name'], as_index=False).mean(numeric_only=True)

    # Set the semester as the index
    # This is necessary for the plot to work correctly (index acts as x-values)
    reviews = reviews.set_index('semester')

    return reviews
