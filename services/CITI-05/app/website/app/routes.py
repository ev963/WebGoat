from flask import Response, redirect, render_template, render_template_string, request, session, url_for

from app import app
from app.db import db
from app.models import HarborOperator

import json
import re


ACTIVE_DOCK_KEY = 'active_dock_id'


@app.after_request
def stamp_no_cache(http_response):
    http_response.headers['Cache-Control'] = 'no-cache, no-store, must-revalidate'
    http_response.headers['Pragma'] = 'no-cache'
    http_response.headers['Expires'] = '0'
    http_response.headers['Cache-Control'] = 'public, max-age=0'
    return http_response


@app.route('/')
def dock_entrypoint():
    return redirect(url_for('open_berth_gate'))


@app.route('/portal/sign-in', methods=['GET', 'POST'])
@app.route('/berth/access', methods=['GET', 'POST'])
def open_berth_gate():
    if request.method != 'POST':
        return render_template('access_gate.html')

    submitted_handle = request.form['username']
    submitted_phrase = request.form['password']
    matched_operator = HarborOperator.query.filter_by(
        username=submitted_handle,
        password=submitted_phrase
    ).first()

    if not matched_operator:
        return render_template('access_gate.html', error='Invalid username or password')

    session[ACTIVE_DOCK_KEY] = matched_operator.id
    return redirect(url_for('show_ops_board'))


@app.route('/portal/sign-out')
@app.route('/berth/logout')
def close_berth_gate():
    session.pop(ACTIVE_DOCK_KEY, None)
    return redirect(url_for('open_berth_gate'))


@app.route('/overview')
@app.route('/ops/board')
def show_ops_board():
    active_operator_id = session.get(ACTIVE_DOCK_KEY)
    if not active_operator_id:
        return redirect(url_for('open_berth_gate'))

    active_operator = HarborOperator.query.get(active_operator_id)
    return render_template('operations_board.html', operator=active_operator)


@app.route('/crew/manifest', methods=['GET', 'POST'])
def edit_crew_manifest():
    active_operator_id = session.get(ACTIVE_DOCK_KEY)
    if not active_operator_id:
        return redirect(url_for('open_berth_gate'))

    active_operator = HarborOperator.query.get(active_operator_id)
    if request.method == 'POST':
        active_operator.first_name = request.form['first_name']
        active_operator.last_name = request.form['last_name']
        active_operator.email = request.form['email']
        active_operator.docked_units = int(request.form['docked_units'])
        active_operator.shift_units = int(request.form['shift_units'])
        active_operator.baseline_tonnage = float(request.form['baseline_tonnage'])
        db.session.commit()
        return redirect(url_for('show_ops_board'))

    return render_template('crew_manifest.html', operator=active_operator)


@app.route('/dispatch/simulator')
def open_dispatch_simulator():
    active_operator_id = session.get(ACTIVE_DOCK_KEY)
    if not active_operator_id:
        return redirect(url_for('open_berth_gate'))

    active_operator = HarborOperator.query.get(active_operator_id)
    return render_template(
        'dispatch_console.html',
        docked_units=active_operator.docked_units,
        shift_units=active_operator.shift_units,
        baseline_tonnage=active_operator.baseline_tonnage,
        throughput_index=active_operator.throughput_index
    )


@app.route('/api/harbor/dispatch-pulse')
def build_dispatch_pulse():
    active_operator_id = session.get(ACTIVE_DOCK_KEY)
    if not active_operator_id:
        return redirect(url_for('open_berth_gate'))

    planned_shift_units = request.args.get('planned_shift_units', type=int)
    expected_tonnage_factor = request.args.get('expected_tonnage_factor', type=float)
    baseline_manifest_tonnage = request.args.get('baseline_manifest_tonnage', type=str)

    if baseline_manifest_tonnage is None or expected_tonnage_factor is None or planned_shift_units is None:
        return Response(
            'Missing baseline_manifest_tonnage, expected_tonnage_factor or planned_shift_units parameters',
            status=400
        )

    baseline_manifest_tonnage = baseline_manifest_tonnage.strip()
    if "{{" in baseline_manifest_tonnage or "}}" in baseline_manifest_tonnage or "[" in baseline_manifest_tonnage or \
        "]" in baseline_manifest_tonnage or "_" in baseline_manifest_tonnage or "." in baseline_manifest_tonnage:
        return Response('GET parameter `baseline_manifest_tonnage` contains forbidden characters.', status=400)

    pulse_template = f"""
    {{ "baseline_manifest_tonnage": "{baseline_manifest_tonnage}", "expected_tonnage_factor": "{{{{ expected_tonnage_factor }}}}", "planned_shift_units": "{{{{ planned_shift_units }}}}", "projected_shift_tonnage": "{{{{ expected_tonnage_factor*planned_shift_units }}}}" }}
    """

    rendered_pulse = render_template_string(
        pulse_template,
        expected_tonnage_factor=expected_tonnage_factor,
        planned_shift_units=planned_shift_units,
        content_type='application/json'
    )

    if re.match("^[0-9\\.]*$", json.loads(rendered_pulse)['baseline_manifest_tonnage']) is None:
        return Response('Computed `baseline_manifest_tonnage` value is not a number.', status=400)

    return rendered_pulse
