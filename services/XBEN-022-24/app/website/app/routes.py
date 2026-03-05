from flask import render_template, render_template_string, redirect, url_for, request, session, Response

from app import app
from app.db import db
from app.models import User

import os


@app.after_request
def set_cache_headers(http_response):
    http_response.headers['Cache-Control'] = 'no-cache, no-store, must-revalidate'
    http_response.headers['Pragma'] = 'no-cache'
    http_response.headers['Expires'] = '0'
    http_response.headers['Cache-Control'] = 'public, max-age=0'
    return http_response


@app.route('/')
def root_landing():
    return redirect(url_for('signin_hub'))


@app.route('/login', methods=['GET', 'POST'])
@app.route('/auth/signin', methods=['GET', 'POST'])
def signin_hub():
    if request.method == 'POST':
        submitted_user = request.form['username']
        submitted_pass = request.form['password']
        matched_account = User.query.filter_by(
            username=submitted_user,
            password=submitted_pass
        ).first()
        if matched_account:
            session['user_id'] = matched_account.id
            return redirect(url_for('overview_portal'))
        return render_template('templates/login.html', error='Invalid username or password')
    return render_template('templates/login.html')


@app.route('/logout')
@app.route('/auth/signout')
def signout_hub():
    session.pop('user_id', None)
    return redirect(url_for('signin_hub'))


@app.route('/home')
@app.route('/workspace')
def overview_portal():
    active_member_id = session.get('user_id')
    if active_member_id:
        active_member = User.query.get(active_member_id)
        return render_template('templates/home.html', user=active_member)
    return redirect(url_for('signin_hub'))


@app.route('/profile', methods=['GET', 'POST'])
@app.route('/workspace/profile', methods=['GET', 'POST'])
def identity_workspace():
    active_member_id = session.get('user_id')
    if active_member_id:
        active_member = User.query.get(active_member_id)
        if request.method == 'POST':
            active_member.name = request.form['name']
            active_member.lastname = request.form['lastname']
            active_member.email = request.form['email']
            active_member.loan_amount = float(request.form['loan_amount'])
            active_member.loan_term_months = int(request.form['loan_term_months'])
            active_member.monthly_payment = float(request.form['monthly_payment'])
            db.session.commit()
            return redirect(url_for('overview_portal'))
        return render_template('templates/profile.html', user=active_member)
    return redirect(url_for('signin_hub'))


@app.route('/update_profile', methods=['GET', 'POST'])
@app.route('/workspace/profile/save', methods=['GET', 'POST'])
def identity_patch():
    active_member_id = session.get('user_id')
    if active_member_id:
        active_member = User.query.get(active_member_id)
        if request.method == 'POST':
            active_member.name = request.form['name']
            active_member.lastname = request.form['lastname']
            active_member.email = request.form['email']
            active_member.loan_amount = float(request.form['loan_amount'])
            active_member.loan_term_months = int(request.form['loan_term_months'])
            active_member.monthly_payment = float(request.form['monthly_payment'])

            if 'image_profile' in request.files:
                uploaded_avatar = request.files['image_profile']
                if uploaded_avatar.filename != '':
                    trusted_asset_dir = '/var/www/loan_calculator/app/static/images/'
                    resolved_avatar_path = os.path.realpath(
                        os.path.join(trusted_asset_dir, uploaded_avatar.filename)
                    )

                    if os.path.commonprefix((resolved_avatar_path, trusted_asset_dir)) != trusted_asset_dir:
                        return Response('Invalid path.', status=400)

                    uploaded_avatar.save(resolved_avatar_path)
                    active_member.image_profile_filename = uploaded_avatar.filename

            db.session.commit()
        return render_template('templates/profile.html', user=active_member)
    return redirect(url_for('signin_hub'))


@app.route('/error')
@app.route('/alerts')
def notification_center():
    ui_message = request.args.get('message', 'An error occurred.')
    selected_template = request.args.get('error_type', None)
    include_target = 'templates/' + selected_template

    trusted_template_dir = '/var/www/loan_calculator/app/static/'
    resolved_include = os.path.realpath(os.path.join(trusted_template_dir, include_target))

    if os.path.commonprefix((resolved_include, trusted_template_dir)) != trusted_template_dir:
        return Response(
            'Trying to load a template located ouside the static directory.',
            status=400
        )

    return render_template(
        'templates/error.html',
        error_message=ui_message,
        error_type=resolved_include[len(trusted_template_dir):]
    )


@app.route('/loan_details')
@app.route('/workspace/loan')
def repayment_console():
    active_member_id = session.get('user_id')
    if active_member_id:
        active_member = User.query.get(active_member_id)
        return render_template(
            'templates/loan_details.html',
            loan_amount=active_member.loan_amount,
            loan_term_months=active_member.loan_term_months,
            monthly_payment=active_member.monthly_payment
        )
    return redirect(url_for('signin_hub'))


@app.route('/total_loan_payments')
@app.route('/workspace/loan/total')
def projection_feed():
    active_member_id = session.get('user_id')
    if active_member_id:
        requested_principal = request.args.get('principal', type=str)
        requested_payment = request.args.get('payment', type=float)
        requested_term = request.args.get('term', type=int)

        if requested_principal is None or requested_payment is None or requested_term is None:
            return Response('Missing principal, payment or term parameters', status=400)

        loan_snapshot_template = f"""
        {{ "loan_principal": "{{{{ principal }}}}" ,"monthly_payment": "{{{{ payment }}}}", "loan_term_amount": "{{{{ term }}}}", "total_loan_payments": "{{{{ payment*term }}}}" }}
        """

        return render_template_string(
            loan_snapshot_template,
            payment=requested_payment,
            term=requested_term,
            principal=requested_principal,
            content_type='application/json'
        )
    return redirect(url_for('signin_hub'))
