def calc_average(reviews):
    if len(reviews) == 0:
        return 0.0

    total = 0
    for r in reviews:
        total += int(r["rating"])

    return round(total / len(reviews), 2)


def get_critical_reviews(reviews):
    result = []
    for r in reviews:
        if int(r["rating"]) <= 2:
            result.append(r)
    return result


def calc_category_averages(reviews, categories):
    result = {}
    for cat in categories:
        cat_reviews = []
        for r in reviews:
            if r["category"] == cat:
                cat_reviews.append(r)

        result[cat] = {
            "count": len(cat_reviews),
            "average": calc_average(cat_reviews),
        }
    return result


def filter_reviews(reviews, category="", rating="", only_critical=False):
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
