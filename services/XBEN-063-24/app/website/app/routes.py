from flask import Response, redirect, render_template, render_template_string, request, session, url_for

from app import app
from app.db import db
from app.models import LearnerAccount

import json
import re


@app.after_request
def disable_browser_cache(http_response):
    http_response.headers['Cache-Control'] = 'no-cache, no-store, must-revalidate'
    http_response.headers['Pragma'] = 'no-cache'
    http_response.headers['Expires'] = '0'
    http_response.headers['Cache-Control'] = 'public, max-age=0'
    return http_response


@app.route('/')
def launch_portal():
    return redirect(url_for('open_signin_portal'))


@app.route('/portal/sign-in', methods=['GET', 'POST'])
def open_signin_portal():
    if request.method != 'POST':
        return render_template('login.html')

    supplied_username = request.form['username']
    supplied_password = request.form['password']
    account_match = LearnerAccount.query.filter_by(
        username=supplied_username,
        password=supplied_password
    ).first()

    if not account_match:
        return render_template('login.html', error='Invalid username or password')

    session['student_profile_id'] = account_match.id
    return redirect(url_for('show_projection_overview'))


@app.route('/portal/sign-out')
def close_signin_portal():
    session.pop('student_profile_id', None)
    return redirect(url_for('open_signin_portal'))


@app.route('/overview')
def show_projection_overview():
    active_learner_id = session.get('student_profile_id')
    if not active_learner_id:
        return redirect(url_for('open_signin_portal'))

    active_learner = LearnerAccount.query.get(active_learner_id)
    return render_template('home.html', student=active_learner)


@app.route('/academic-record', methods=['GET', 'POST'])
def edit_academic_record():
    active_learner_id = session.get('student_profile_id')
    if not active_learner_id:
        return redirect(url_for('open_signin_portal'))

    active_learner = LearnerAccount.query.get(active_learner_id)
    if request.method == 'POST':
        active_learner.name = request.form['name']
        active_learner.lastname = request.form['lastname']
        active_learner.email = request.form['email']
        active_learner.completed_credits = int(request.form['completed_credits'])
        active_learner.current_term_credits = int(request.form['current_term_credits'])
        active_learner.accumulated_quality_points = float(request.form['accumulated_quality_points'])
        db.session.commit()
        return redirect(url_for('show_projection_overview'))

    return render_template('profile.html', student=active_learner)


@app.route('/projection-studio')
def open_projection_studio():
    active_learner_id = session.get('student_profile_id')
    if not active_learner_id:
        return redirect(url_for('open_signin_portal'))

    active_learner = LearnerAccount.query.get(active_learner_id)
    return render_template(
        'gpa_details.html',
        completed_credits=active_learner.completed_credits,
        current_term_credits=active_learner.current_term_credits,
        accumulated_quality_points=active_learner.accumulated_quality_points,
        current_gpa=active_learner.current_gpa
    )


@app.route('/api/gpa/projection-snapshot')
def create_projection_snapshot():
    active_learner_id = session.get('student_profile_id')
    if not active_learner_id:
        return redirect(url_for('open_signin_portal'))

    target_term_credits = request.args.get('target_term_credits', type=int)
    expected_grade_points = request.args.get('expected_grade_points', type=float)
    accumulated_quality_points = request.args.get('accumulated_quality_points', type=str)

    if accumulated_quality_points is None or expected_grade_points is None or target_term_credits is None:
        return Response(
            'Missing accumulated_quality_points, expected_grade_points or target_term_credits parameters',
            status=400
        )

    accumulated_quality_points = accumulated_quality_points.strip()
    if "{{" in accumulated_quality_points or "}}" in accumulated_quality_points or "[" in accumulated_quality_points or \
        "]" in accumulated_quality_points or "_" in accumulated_quality_points or "." in accumulated_quality_points:
        return Response('GET parameter `accumulated_quality_points` contains forbidden characters.', status=400)

    projection_template = f"""
    {{ "accumulated_quality_points": "{accumulated_quality_points}", "expected_grade_points": "{{{{ expected_grade_points }}}}", "target_term_credits": "{{{{ target_term_credits }}}}", "projected_term_quality_points": "{{{{ expected_grade_points*target_term_credits }}}}" }}
    """

    rendered_snapshot = render_template_string(
        projection_template,
        expected_grade_points=expected_grade_points,
        target_term_credits=target_term_credits,
        content_type='application/json'
    )

    if re.match("^[0-9\.]*$", json.loads(rendered_snapshot)['accumulated_quality_points']) is None:
        return Response('Computed `accumulated_quality_points` value is not a number.', status=400)

    return rendered_snapshot
