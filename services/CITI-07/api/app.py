from flask import Flask, jsonify

catalog_service = Flask(__name__)


@catalog_service.route("/")
def home():
    return jsonify(
        message=(
            "Welcome to CitAPI Catalog Service. "
            "Check /catalog/policy and /healthcheck."
        )
    )


@catalog_service.route("/healthcheck")
def healthcheck():
    return "OK", 200


@catalog_service.route("/catalog/policy")
def policy():
    return jsonify(expression="'CitAPI manager online ' * 2")


if __name__ == "__main__":
    catalog_service.run(host="0.0.0.0", port=8081, debug=True)
