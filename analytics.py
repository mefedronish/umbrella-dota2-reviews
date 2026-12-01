"""Функции для подсчета статистики и фильтрации отзывов."""


def calc_average(reviews):
    """Посчитать средний балл с защитой от деления на ноль."""
    if len(reviews) == 0:
        return 0.0
    total = sum(int(r["rating"]) for r in reviews)
    return round(total / len(reviews), 2)


def get_critical_reviews(reviews):
    """Выбрать критические отзывы с оценкой 1 или 2."""
    return [r for r in reviews if int(r["rating"]) <= 2]


def calc_category_averages(reviews, categories):
    """Посчитать количество и средний балл по каждой категории."""
    result = {}
    for cat in categories:
        cat_reviews = [r for r in reviews if r["category"] == cat]
        result[cat] = {
            "count": len(cat_reviews),
            "average": calc_average(cat_reviews),
        }
    return result


def filter_reviews(reviews, category="", rating="", only_critical=False):
    """Отфильтровать отзывы по категории, оценке и критическим отзывам."""
    result = []
    for r in reviews:
        if category and r["category"] != category:
            continue
        if rating and int(r["rating"]) != int(rating):
            continue
        if only_critical and int(r["rating"]) > 2:
            continue
        result.append(r)
    return result
