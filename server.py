"""Локальный веб-сервер для сбора и анализа отзывов Umbrella Dota 2."""

import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

BASE_DIR = Path(__file__).resolve().parent
DATA_FILE = BASE_DIR / "reviews.json"
WEB_DIR = BASE_DIR / "web"

CATEGORIES = [
    "Стабильность и FPS",
    "Работа скриптов на героев",
    "Удобство меню и настроек",
    "Поддержка и обновления",
]


def load_reviews(path=DATA_FILE):
    """Загрузить список отзывов из JSON-файла."""
    if not Path(path).exists():
        return []
    text = Path(path).read_text(encoding="utf-8").strip()
    if not text:
        return []
    return json.loads(text)


def save_reviews(reviews, path=DATA_FILE):
    """Сохранить список отзывов в JSON-файл."""
    Path(path).write_text(
        json.dumps(reviews, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )


class ReviewHandler(BaseHTTPRequestHandler):
    data_file = DATA_FILE

    def log_message(self, format, *args):
        pass

    def send_json(self, status, data):
        body = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def read_json(self):
        length = int(self.headers.get("Content-Length", "0"))
        raw = self.rfile.read(length).decode("utf-8")
        return json.loads(raw) if raw else {}

    def do_GET(self):
        parsed = urlparse(self.path)

        if parsed.path == "/api/admin":
            query = parse_qs(parsed.query)
            cat_filter = query.get("category", [""])[0]
            rating_filter = query.get("rating", [""])[0]
            only_crit = query.get("critical", [""])[0] == "1"

            reviews = load_reviews(self.data_file)

            # Подсчет общего среднего балла и критических отзывов
            total_sum = 0
            critical_count = 0
            for r in reviews:
                total_sum += int(r["rating"])
                if int(r["rating"]) <= 2:
                    critical_count += 1
            avg = round(total_sum / len(reviews), 2) if len(reviews) > 0 else 0.0

            # Подсчет среднего балла по каждой категории
            cat_stats = {}
            for cat in CATEGORIES:
                s = 0
                c = 0
                for r in reviews:
                    if r["category"] == cat:
                        s += int(r["rating"])
                        c += 1
                cat_stats[cat] = {"count": c, "average": round(s / c, 2) if c > 0 else 0.0}

            # Фильтрация отзывов
            filtered = []
            for r in reviews:
                if cat_filter and r["category"] != cat_filter:
                    continue
                if rating_filter and int(r["rating"]) != int(rating_filter):
                    continue
                if only_crit and int(r["rating"]) > 2:
                    continue
                filtered.append(r)

            self.send_json(200, {
                "total": len(reviews),
                "average": avg,
                "critical_count": critical_count,
                "categories": cat_stats,
                "reviews": filtered,
            })
            return

        # Отдача статических файлов из папки web/
        rel = "index.html" if parsed.path in ("", "/") else parsed.path.lstrip("/")
        file_path = WEB_DIR / rel
        if not file_path.is_file():
            self.send_json(404, {"error": "Страница не найдена"})
            return

        mime = "text/html; charset=utf-8"
        if file_path.suffix == ".css":
            mime = "text/css; charset=utf-8"
        elif file_path.suffix == ".js":
            mime = "application/javascript; charset=utf-8"

        content = file_path.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", mime)
        self.send_header("Content-Length", str(len(content)))
        self.end_headers()
        self.wfile.write(content)

    def do_POST(self):
        if self.path == "/api/reviews":
            data = self.read_json()
            reviews = load_reviews(self.data_file)
            new_id = max((r["id"] for r in reviews), default=0) + 1
            record = {
                "id": new_id,
                "author": str(data.get("author", "")).strip(),
                "date": str(data.get("date", "")).strip(),
                "category": str(data.get("category", "")).strip(),
                "rating": int(data.get("rating", 0)),
                "comment": str(data.get("comment", "")).strip(),
            }
            reviews.append(record)
            save_reviews(reviews, self.data_file)
            self.send_json(201, {"review": record})
            return

        if self.path == "/api/login":
            self.send_json(200, {"token": "admin-ok"})
            return

        self.send_json(404, {"error": "Неизвестный маршрут"})


if __name__ == "__main__":
    server = HTTPServer(("127.0.0.1", 8000), ReviewHandler)
    print("Сервер запущен: http://127.0.0.1:8000")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nСервер остановлен.")
        server.server_close()
