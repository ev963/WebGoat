from flask import Flask, render_template
import json
import requests

citapi_manager = Flask(__name__)


def _fetch_text(url):
    return requests.get(url, timeout=5).text


@citapi_manager.route("/manager/console")
def service_manager_console():
    catalog_locator = _fetch_text("http://citapi_gateway/manager/source/view").strip()
    policy_payload = _fetch_text(catalog_locator)
    expression_result = eval(json.loads(policy_payload)["expression"])

    tenant_alias = _fetch_text("http://citapi_gateway/manager/tenant/view").strip()
    return render_template(
        "index.html",
        catalog_locator=catalog_locator,
        tenant_alias=tenant_alias,
        expression_result=expression_result,
    )


@citapi_manager.route("/healthcheck")
def healthcheck():
    return "OK", 200


if __name__ == "__main__":
    citapi_manager.run(host="0.0.0.0", port=8080, debug=True)
