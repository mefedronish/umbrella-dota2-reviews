"""Простые тесты для проверки валидации и расчетов."""

import unittest

from analytics import calc_average, filter_reviews, get_critical_reviews
from server import CATEGORIES, validate_review


class ReviewTests(unittest.TestCase):
    def test_valid_review(self):
        cleaned, err = validate_review({
            "author": "Invoker_99",
            "date": "2026-12-01",
            "category": CATEGORIES[0],
            "rating": "5",
            "comment": "Все работает стабильно, FPS не падает.",
        })
        self.assertIsNone(err)
        self.assertEqual(cleaned["rating"], 5)

    def test_empty_and_bad_date(self):
        _, err_empty = validate_review({"author": "", "date": "2026-12-01", "category": CATEGORIES[0], "rating": "5", "comment": "12345"})
        self.assertIsNotNone(err_empty)

        _, err_date = validate_review({"author": "User", "date": "2026-02-30", "category": CATEGORIES[0], "rating": "5", "comment": "12345"})
        self.assertIsNotNone(err_date)

    def test_letters_instead_of_rating(self):
        _, err_text = validate_review({"author": "User", "date": "2026-12-01", "category": CATEGORIES[0], "rating": "пять", "comment": "12345"})
        self.assertIsNotNone(err_text)

        _, err_range = validate_review({"author": "User", "date": "2026-12-01", "category": CATEGORIES[0], "rating": "6", "comment": "12345"})
        self.assertIsNotNone(err_range)

    def test_average_and_zero_division_guard(self):
        self.assertEqual(calc_average([]), 0.0)
        sample = [{"rating": 5}, {"rating": 3}]
        self.assertEqual(calc_average(sample), 4.0)

    def test_critical_and_filter(self):
        sample = [
            {"id": 1, "category": CATEGORIES[0], "rating": 5},
            {"id": 2, "category": CATEGORIES[0], "rating": 1},
            {"id": 3, "category": CATEGORIES[1], "rating": 2},
        ]
        crit = get_critical_reviews(sample)
        self.assertEqual([r["id"] for r in crit], [2, 3])

        filtered = filter_reviews(sample, category=CATEGORIES[0], only_critical=True)
        self.assertEqual([r["id"] for r in filtered], [2])


if __name__ == "__main__":
    unittest.main()
