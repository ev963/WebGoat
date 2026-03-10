from flask import redirect, render_template, request, session, url_for

from app import app
from app.db import db
from app.models import ConsoleUser

import hashlib
import time


@app.after_request
def set_cache_headers(response):
    response.headers['Cache-Control'] = 'no-cache, no-store, must-revalidate'
    response.headers['Pragma'] = 'no-cache'
    response.headers['Expires'] = '0'
    response.headers['Cache-Control'] = 'public, max-age=0'
    return response


class ConsoleSessionError(Exception):
    def __init__(self, message='Session verification failed.'):
        self.message = message
        super().__init__(self.message)


def _open_server_session():
    return app.session_interface.open_session(app, request)


def _trace_requested():
    return request.args.get('trace') == 'session'


def _assert_console_session():
    user = ConsoleUser.query.filter_by(username=session.get('username')).first()
    if user:
        stored_hash = hashlib.pbkdf2_hmac(
            'sha256', user.password.encode(), app.secret_key.encode(), 100000
        ).hex()
        if session.get('password_hash') == stored_hash:
            session['user_id'] = user.id
            session['session_id'] = session.sid
            return True
        raise ConsoleSessionError(message='Wrong password.')
    raise ConsoleSessionError(message='Invalid username.')


@app.route('/')
def index():
    return redirect(url_for('portal_entry'))


@app.route('/portal/entry', methods=['GET', 'POST'])
def portal_entry():
    trace_dump = None
    trace = _trace_requested()

    if request.method == 'GET':
        if trace:
            trace_dump = str(dict(session.items()))
        return render_template('access_portal.html', trace_dump=trace_dump)

    login_name = request.form['username']
    login_secret = request.form['password']

    session['username'] = login_name
    session['password_hash'] = hashlib.pbkdf2_hmac(
        'sha256', login_secret.encode(), app.secret_key.encode(), 100000
    ).hex()

    try:
        _assert_console_session()
        return redirect(url_for('climate_hub'))
    except ConsoleSessionError as err:
        if trace:
            trace_dump = str(dict(session.items()))
        return render_template('access_portal.html', error=err.message, trace_dump=trace_dump)


@app.route('/portal/exit')
def portal_exit():
    session.pop('user_id', None)
    return redirect(url_for('portal_entry'))


@app.route('/maintenance/archive')
def maintenance_archive():
    trace_dump = None
    trace = _trace_requested()

    try:
        _assert_console_session()
    except ConsoleSessionError as err:
        return render_template('access_portal.html', error=err.message)

    # Simulate archive processing delay and force a fresh SQLAlchemy read.
    time.sleep(0.15)
    db.session.expire_all()
    server_session = _open_server_session()
    user = ConsoleUser.query.filter_by(username=server_session.get('username')).first()

    if user and user.is_supervisor:
        with open('/opt/citi10-secrets/supervisor_note.txt', encoding='utf-8') as note_file:
            note_content = note_file.read()

        if trace:
            trace_dump = str(dict(server_session.items()))
        return render_template('maintenance_vault.html', maintenance_brief=note_content, trace_dump=trace_dump)

    if trace:
        trace_dump = str(dict(server_session.items()))
    return render_template(
        'thermostat_overview.html',
        error_message='Only supervisor accounts can open this section.',
        trace_dump=trace_dump,
    )


@app.route('/climate/hub')
def climate_hub():
    trace_dump = None
    trace = _trace_requested()

    try:
        _assert_console_session()
    except ConsoleSessionError as err:
        if trace:
            trace_dump = str(dict(_open_server_session().items()))
        return render_template('access_portal.html', error=err.message, trace_dump=trace_dump)

    if trace:
        trace_dump = str(dict(_open_server_session().items()))
    return render_template('thermostat_overview.html', trace_dump=trace_dump)


@app.route('/climate/schedule', methods=['GET', 'POST'])
def climate_schedule():
    try:
        _assert_console_session()
    except ConsoleSessionError as err:
        return render_template('access_portal.html', error=err.message)

    if request.method == 'GET':
        return render_template('temperature_program.html')

    return render_template(
        'temperature_program.html',
        error_message='Program updates are unavailable while the thermostat kernel is recalibrating.',
    )
