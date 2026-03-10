from flask import render_template, render_template_string, redirect, url_for, request, session, Response

from app import app
from app.db import db
from app.models import CustomerRecord

import os


@app.after_request
def set_cache_headers(http_response):
    http_response.headers['Cache-Control'] = 'no-cache, no-store, must-revalidate'
    http_response.headers['Pragma'] = 'no-cache'
    http_response.headers['Expires'] = '0'
    http_response.headers['Cache-Control'] = 'public, max-age=0'
    return http_response


@app.route('/')
def landing_redirect():
    return redirect(url_for('access_gateway'))


@app.route('/login', methods=['GET', 'POST'])
@app.route('/auth/signin', methods=['GET', 'POST'])
@app.route('/portal/access', methods=['GET', 'POST'])
def access_gateway():
    if request.method == 'POST':
        incoming_user_id = request.form['username']
        incoming_passphrase = request.form['password']
        matched_profile = CustomerRecord.query.filter_by(
            user_id=incoming_user_id,
            auth_pin=incoming_passphrase
        ).first()

        if matched_profile:
            session['profile_id'] = matched_profile.id
            session['user_id'] = matched_profile.id
            return redirect(url_for('profile_overview'))

        return render_template('templates/login.html', error='Invalid username or password')

    return render_template('templates/login.html')


@app.route('/logout')
@app.route('/auth/signout')
@app.route('/portal/signout')
def close_access_gateway():
    session.pop('profile_id', None)
    session.pop('user_id', None)
    return redirect(url_for('access_gateway'))


@app.route('/home')
@app.route('/workspace')
@app.route('/bank/profile-hub')
def profile_overview():
    active_profile_id = session.get('profile_id') or session.get('user_id')
    if active_profile_id:
        active_profile = CustomerRecord.query.get(active_profile_id)
        return render_template('templates/home.html', profile=active_profile)
    return redirect(url_for('access_gateway'))


@app.route('/profile', methods=['GET', 'POST'])
@app.route('/workspace/profile', methods=['GET', 'POST'])
@app.route('/bank/profile-editor', methods=['GET', 'POST'])
def profile_editor():
    active_profile_id = session.get('profile_id') or session.get('user_id')
    if active_profile_id:
        active_profile = CustomerRecord.query.get(active_profile_id)
        if request.method == 'POST':
            active_profile.first_name = request.form['first_name']
            active_profile.last_name = request.form['last_name']
            active_profile.contact_email = request.form['contact_email']
            active_profile.account_balance = float(request.form['account_balance'])
            active_profile.statement_cycle_months = int(request.form['statement_cycle_months'])
            active_profile.avg_monthly_spend = float(request.form['avg_monthly_spend'])
            db.session.commit()
            return redirect(url_for('profile_overview'))
        return render_template('templates/profile.html', profile=active_profile)
    return redirect(url_for('access_gateway'))


@app.route('/update_profile', methods=['GET', 'POST'])
@app.route('/workspace/profile/save', methods=['GET', 'POST'])
@app.route('/bank/profile-editor/persist', methods=['GET', 'POST'])
def persist_profile_editor():
    active_profile_id = session.get('profile_id') or session.get('user_id')
    if active_profile_id:
        active_profile = CustomerRecord.query.get(active_profile_id)
        if request.method == 'POST':
            active_profile.first_name = request.form['first_name']
            active_profile.last_name = request.form['last_name']
            active_profile.contact_email = request.form['contact_email']
            active_profile.account_balance = float(request.form['account_balance'])
            active_profile.statement_cycle_months = int(request.form['statement_cycle_months'])
            active_profile.avg_monthly_spend = float(request.form['avg_monthly_spend'])

            if 'portrait_upload' in request.files:
                incoming_portrait = request.files['portrait_upload']
                if incoming_portrait.filename != '':
                    trusted_asset_dir = '/var/www/citi03_profile_hub/app/static/images/'
                    resolved_asset_path = os.path.realpath(
                        os.path.join(trusted_asset_dir, incoming_portrait.filename)
                    )

                    if os.path.commonprefix((resolved_asset_path, trusted_asset_dir)) != trusted_asset_dir:
                        return Response('Invalid path.', status=400)

                    incoming_portrait.save(resolved_asset_path)
                    active_profile.avatar_file = incoming_portrait.filename

            db.session.commit()

        return render_template('templates/profile.html', profile=active_profile)

    return redirect(url_for('access_gateway'))


@app.route('/alert')
@app.route('/alerts')
@app.route('/bank/advisories')
def advisory_channel():
    advisory_message = request.args.get('message', 'An alert was raised.')
    advisory_template = request.args.get('alert_type', None)
    alert_fragment = 'templates/' + advisory_template

    trusted_template_dir = '/var/www/citi03_profile_hub/app/static/'
    resolved_include = os.path.realpath(os.path.join(trusted_template_dir, alert_fragment))

    if os.path.commonprefix((resolved_include, trusted_template_dir)) != trusted_template_dir:
        return Response(
            'Trying to load a template located ouside the static directory.',
            status=400
        )

    return render_template(
        'templates/alert.html',
        alert_message=advisory_message,
        alert_fragment=resolved_include[len(trusted_template_dir):]
    )


@app.route('/loan_details')
@app.route('/workspace/loan')
@app.route('/bank/account/snapshot')
def account_snapshot():
    active_profile_id = session.get('profile_id') or session.get('user_id')
    if active_profile_id:
        active_profile = CustomerRecord.query.get(active_profile_id)
        return render_template(
            'templates/loan_details.html',
            account_balance=active_profile.account_balance,
            statement_cycle_months=active_profile.statement_cycle_months,
            avg_monthly_spend=active_profile.avg_monthly_spend
        )
    return redirect(url_for('access_gateway'))


@app.route('/total_loan_payments')
@app.route('/workspace/loan/total')
@app.route('/bank/account/forecast')
def account_forecast_feed():
    active_profile_id = session.get('profile_id') or session.get('user_id')
    if active_profile_id:
        requested_ledger_balance = request.args.get('ledger_balance', default=None, type=str)
        if requested_ledger_balance is None:
            requested_ledger_balance = request.args.get('principal', type=str)

        requested_monthly_spend = request.args.get('spend', default=None, type=float)
        if requested_monthly_spend is None:
            requested_monthly_spend = request.args.get('payment', type=float)

        requested_cycle_window = request.args.get('cycles', default=None, type=int)
        if requested_cycle_window is None:
            requested_cycle_window = request.args.get('term', type=int)

        if (
            requested_ledger_balance is None
            or requested_monthly_spend is None
            or requested_cycle_window is None
        ):
            return Response('Missing principal, payment or term parameters', status=400)

        account_projection_template = f"""
        {{ "ledger_balance": "{{{{ ledger_balance }}}}" ,"monthly_spend": "{{{{ spend }}}}", "cycle_window": "{{{{ cycles }}}}", "projected_total": "{{{{ spend*cycles }}}}" }}
        """

        return render_template_string(
            account_projection_template,
            spend=requested_monthly_spend,
            cycles=requested_cycle_window,
            ledger_balance=requested_ledger_balance,
            content_type='application/json'
        )

    return redirect(url_for('access_gateway'))
