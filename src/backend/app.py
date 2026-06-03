from datetime import datetime

from flask import Flask, jsonify, request
from flask.views import MethodView
from pydantic import ValidationError

from backend.repository import ReadingRepository
from backend.service import ReadingService


class ReadingView(MethodView):
    init_every_request = False

    def __init__(self, service: ReadingService) -> None:
        self.service = service

    def post(self):
        try:
            reading = self.service.save(request.get_json(force=True))
        except ValidationError as error:
            return jsonify({"error": error.errors()}), 400
        return jsonify(reading.model_dump(mode="json")), 201


class NearestReadingView(MethodView):
    init_every_request = False

    def __init__(self, service: ReadingService) -> None:
        self.service = service

    def get(self):
        try:
            measured_at = datetime.fromisoformat(request.args["measured_at"])
            kind = request.args.get("kind", "weather")
            reading = self.service.nearest(measured_at, kind)
        except KeyError:
            return jsonify({"error": "measured_at is required"}), 400
        except ValueError as error:
            return jsonify({"error": str(error)}), 400
        except LookupError as error:
            return jsonify({"error": str(error)}), 404
        return jsonify(reading)


def create_app() -> Flask:
    app = Flask(__name__)
    repository = ReadingRepository()
    service = ReadingService(repository)

    app.add_url_rule("/readings", view_func=ReadingView.as_view("readings", service), methods=["POST"])
    app.add_url_rule(
        "/readings/nearest",
        view_func=NearestReadingView.as_view("nearest_reading", service),
        methods=["GET"],
    )
    return app


if __name__ == "__main__":
    create_app().run()
