"""

This file contains the main function that acts as the entry point for the program.

It loads the review data from a JSON file, process them, and then plots the trend of the instructor ratings over time.

"""

from visualize import plot_instructor_trend
from process import load_reviews, process_data


def main():
    reviews = load_reviews("data/reviews.json")
    reviews = process_data(reviews)
    plot_instructor_trend(reviews)


if __name__ == '__main__':
    main()
