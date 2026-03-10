import base64
import pickle
from uuid import uuid4

from flask import make_response, redirect, render_template, request, url_for

from app import app
from app.models import PlaylistEntry


PLAYLIST_COOKIE_KEY = "playlist_cache"
LISTENER_COOKIE_KEY = "listener_key"
EMPTY_PLAYLIST_COOKIE = base64.b64encode(pickle.dumps([])).decode("ISO-8859-1")


def _decode_playlist_payload(serialized_playlist):
    payload = base64.b64decode(serialized_playlist)
    return pickle.loads(payload)


def _encode_playlist_payload(playlist_rows):
    serialized_playlist = pickle.dumps(playlist_rows)
    return base64.b64encode(serialized_playlist).decode("ISO-8859-1")


def _has_track_title(playlist_rows, track_title):
    return any(row.track_title == track_title for row in playlist_rows)


def _remove_track(playlist_rows, track_title):
    for row_index, row in enumerate(playlist_rows):
        if row.track_title == track_title:
            del playlist_rows[row_index]
            return True
    return False


def _playlist_response(playlist_rows, listener_key):
    response = make_response(
        render_template(
            "playlist_dashboard.html",
            playlist_rows=playlist_rows,
            listener_key=listener_key,
        )
    )
    response.set_cookie(PLAYLIST_COOKIE_KEY, _encode_playlist_payload(playlist_rows))
    response.set_cookie(LISTENER_COOKIE_KEY, listener_key)
    return response


@app.after_request
def apply_no_cache_headers(response):
    response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate, max-age=0"
    response.headers["Pragma"] = "no-cache"
    response.headers["Expires"] = "0"
    return response


@app.route("/")
def home():
    return redirect(url_for("playlist_hub"))


@app.route("/studio")
def playlist_hub():
    if request.cookies.get(PLAYLIST_COOKIE_KEY) and request.cookies.get(LISTENER_COOKIE_KEY):
        playlist_rows = _decode_playlist_payload(request.cookies.get(PLAYLIST_COOKIE_KEY))
        listener_key = request.cookies.get(LISTENER_COOKIE_KEY)
        return render_template(
            "playlist_dashboard.html",
            playlist_rows=playlist_rows,
            listener_key=listener_key,
        )

    listener_key = uuid4().hex
    response = make_response(
        render_template(
            "playlist_dashboard.html",
            playlist_rows=[],
            listener_key=listener_key,
        )
    )
    response.set_cookie(PLAYLIST_COOKIE_KEY, EMPTY_PLAYLIST_COOKIE)
    response.set_cookie(LISTENER_COOKIE_KEY, listener_key)
    response.headers["Powered-By"] = "Flask"
    return response


@app.route("/library/save", methods=["GET", "POST"])
def save_track():
    if request.method == "GET":
        return render_template("track_submit.html")

    if not request.cookies.get(PLAYLIST_COOKIE_KEY) or not request.cookies.get(LISTENER_COOKIE_KEY):
        return redirect(url_for("playlist_hub"))

    track_title = request.form.get("track_name", "")
    artist_name = request.form.get("artist_name", "")
    preview_url = request.form.get("preview_url", "")
    playlist_rows = _decode_playlist_payload(request.cookies.get(PLAYLIST_COOKIE_KEY))

    if _has_track_title(playlist_rows, track_title):
        return render_template("track_submit.html", error="Track title already exists")

    playlist_rows.append(
        PlaylistEntry(
            track_title=track_title,
            artist_name=artist_name,
            preview_url=preview_url,
        )
    )
    listener_key = request.cookies.get(LISTENER_COOKIE_KEY)
    return _playlist_response(playlist_rows, listener_key)


@app.route("/library/drop")
def drop_track():
    if not request.args.get("track"):
        return redirect(url_for("playlist_hub"))

    track_title = request.args.get("track")
    playlist_rows = _decode_playlist_payload(request.cookies.get(PLAYLIST_COOKIE_KEY))
    listener_key = request.cookies.get(LISTENER_COOKIE_KEY)

    if _remove_track(playlist_rows, track_title):
        return _playlist_response(playlist_rows, listener_key)

    return redirect(url_for("playlist_hub"))


@app.route("/studio/info")
def studio_info():
    return render_template("studio_info.html")
