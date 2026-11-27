import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.axes import Axes

from process import format_semester_number


def plot_instructor_trend(reviews: pd.DataFrame):
    # Get the columns that contain the word 'ratings'.
    columns = reviews.columns[reviews.columns.str.contains("rating")].tolist()

    # Create a figure with subplots for each rating column.
    fig, axs = plt.subplots(figsize=(12, 18), nrows=len(columns), sharex=True)

    # Plot the trend of each rating column.
    for i, column in enumerate(columns):
        # Get the ith axes.
        # noinspection PyTypeChecker
        ax: Axes = axs[i]

        # Plot the trend of the rating column on the axes.
        trend_plotter(ax, reviews, column)

    # Set the figure title and adjust the layout.
    fig.suptitle('COMP 1023 Rating Trends')
    fig.tight_layout(rect=(0.0, 0.0, 1.0, 0.995))

    # Display the plot.
    plt.show()


def trend_plotter(ax: Axes, reviews: pd.DataFrame, rating_column: str) -> None:
    """
    Plots the trend of the instructor ratings over time.

    :param ax: The axes to plot on.
    :param reviews: The reviews data frame.
    :param rating_column: The rating column to plot. It can be one of the following: 'rating_content',
    'rating_teaching', 'rating_grading', 'rating_workload', 'overall_rating'.
    """

    # Group the reviews by instructor name in order to iterate over each instructor later.
    grouped_reviews = reviews.groupby(['instructor_name'])

    for instructor_name, review_group in grouped_reviews:
        # TODO 3.1 Begin
        ax.plot(review_group.index, review_group[rating_column], marker='o', label=instructor_name, ls='--')
        # TODO 3.1 End

    # Set the x-axis labels to be rotated 45 degrees and right-aligned for better readability.
    plt.setp(ax.get_xticklabels(), rotation=45, ha='right', rotation_mode='anchor')

    # Set the x-axis major locator to only show labels for the semesters that have reviews.
    ax.xaxis.set_major_locator(plt.FixedLocator(reviews.index.unique()))
    # Set the x-axis label formatter to format the semester numbers into semester strings.
    ax.xaxis.set_major_formatter(plt.FuncFormatter(lambda x, _: format_semester_number(x)))

    # TODO 3.2 Begin
    # Set the x-axis and y-axis labels and the plot title.
    # Add a legend, grid
    ax.set_xlabel('Semester')
    ax.set_ylabel(rating_column)
    ax.set_title('')
    ax.legend()
    ax.grid(True)
    

    # TODO 3.2 End


def main():
    reviews = pd.DataFrame({
        'semester': [50, 54, 58, 66, 70, 70],
        'rating_content': [4, 3, 4, 4, 4, 4],
        'rating_teaching': [4, 4, 3, 1, 3, 3],
        'rating_grading': [4, 2, 4, 3, 2, 2],
        'rating_workload': [1, 1, 3, 4, 4, 4],
        'overall_rating': [3.25, 2.5, 3.5, 3, 3.25, 3.25],
        'instructor_name': ['Jason', 'Desmond', 'Harry', 'Martin', 'Desmond', 'Harry']
    })
    reviews.set_index('semester', inplace=True)
    fig, ax = plt.subplots(figsize=(8, 6))
    trend_plotter(ax, reviews, 'overall_rating')
    fig.tight_layout()
    plt.show()


if __name__ == '__main__':
    main()
