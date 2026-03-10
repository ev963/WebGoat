from flask import Response, redirect, render_template, render_template_string, request, session, url_for

from app import app
from app.db import db
from app.models import ClimateOperator


@app.after_request
def set_cache_headers(response):
    response.headers['Cache-Control'] = 'no-cache, no-store, must-revalidate'
    response.headers['Pragma'] = 'no-cache'
    response.headers['Expires'] = '0'
    response.headers['Cache-Control'] = 'public, max-age=0'
    return response


def _forwarded_prefix():
    raw_prefix = request.headers.get('X-Forwarded-Prefix', '')
    if not raw_prefix:
        return ''
    first = raw_prefix.split(',')[0].strip()
    if not first:
        return ''
    return '/' + first.strip('/')


def prefixed_url_for(endpoint, **values):
    base_path = url_for(endpoint, **values)
    prefix = _forwarded_prefix()
    if prefix and base_path.startswith('/'):
        return prefix + base_path
    return base_path


@app.context_processor
def inject_prefixed_helpers():
    return {'prefixed_url_for': prefixed_url_for}


def _active_operator():
    operator_id = session.get('operator_id')
    if not operator_id:
        return None
    return ClimateOperator.query.get(operator_id)


@app.route('/')
def index():
    return redirect(prefixed_url_for('entry_gate'))


@app.route('/entry/gate', methods=['GET', 'POST'])
def entry_gate():
    if request.method == 'POST':
        login_name = request.form['username']
        login_secret = request.form['password']
        operator = ClimateOperator.query.filter_by(username=login_name, password=login_secret).first()
        if operator:
            session['operator_id'] = operator.id
            return redirect(prefixed_url_for('command_bridge'))
        return render_template('access_gate.html', error='Invalid username or password')

    return render_template('access_gate.html')


@app.route('/exit/gate')
def exit_gate():
    session.pop('operator_id', None)
    return redirect(prefixed_url_for('entry_gate'))


@app.route('/command/bridge')
def command_bridge():
    operator = _active_operator()
    if not operator:
        return redirect(prefixed_url_for('entry_gate'))
    return render_template('control_center.html', operator=operator)


@app.route('/command/operator', methods=['GET', 'POST'])
def operator_console():
    operator = _active_operator()
    if not operator:
        return redirect(prefixed_url_for('entry_gate'))

    if request.method == 'POST':
        operator.name = request.form['name']
        operator.lastname = request.form['lastname']
        operator.email = request.form['email']
        operator.target_temp_c = float(request.form['target_temp_c'])
        operator.window_hours = int(request.form['window_hours'])
        operator.avg_power_draw = float(request.form['avg_power_draw'])
        db.session.commit()
        return redirect(prefixed_url_for('command_bridge'))

    return render_template('operator_profile.html', operator=operator)


@app.route('/command/program')
def thermal_program():
    operator = _active_operator()
    if not operator:
        return redirect(prefixed_url_for('entry_gate'))

    return render_template(
        'energy_plan.html',
        target_temp_c=operator.target_temp_c,
        window_hours=operator.window_hours,
        avg_power_draw=operator.avg_power_draw,
    )


@app.route('/command/forecast')
def climate_forecast():
    operator = _active_operator()
    if not operator:
        return redirect(prefixed_url_for('entry_gate'))

    baseline = request.args.get('baseline', type=str)
    draw_kw = request.args.get('draw_kw', type=float)
    hours = request.args.get('hours', type=int)

    if baseline is None or draw_kw is None or hours is None:
        return Response('Missing baseline, draw_kw or hours parameters', status=400)

    json_template = f"""
    {{ "baseline": "{{{{ baseline }}}}", "draw_kw": "{{{{ draw_kw }}}}", "hours": "{{{{ hours }}}}", "projected_energy": "{{{{ draw_kw*hours }}}}" }}
    """
    rendered = render_template_string(json_template, baseline=baseline, draw_kw=draw_kw, hours=hours)
    return Response(rendered, mimetype='application/json')


@app.route('/command/thermal-grid')
def thermal_grid():
    window = request.args.get('window', type=str)
    if window is None:
        return Response('Missing window parameter.', status=400)

    if '{' in window or '}' in window or '%' in window:
        return Response('GET parameter `window` contains forbidden characters.', status=400)

    grid_template = f"""
<!DOCTYPE html>
<html lang=\"en\"> 
<head>
    <meta charset=\"UTF-8\">
    <meta name=\"viewport\" content=\"width=device-width, initial-scale=1.0\">
    <title>Thermal Window Planner</title>
    <style>
        body {{
            font-family: Arial, sans-serif;
            margin: 20px;
        }}
        table {{
            width: 100%;
            border-collapse: collapse;
            margin-top: 20px;
        }}
        th, td {{
            border: 1px solid #333;
            padding: 8px;
            text-align: center;
        }}
    </style>
</head>
<body>
    <h2>Thermal Window Planner</h2>
    <p>This module is still under calibration.</p>
    <table>
        <thead>
            <tr>
                <th>Window Slot</th>
                <th>Target Temp C</th>
                <th>Estimated Draw kW</th>
            </tr>
        </thead>
        <tbody>
            {{% for slot in range({window}) %}}
            <tr>
                <td>{{{{ slot + 1 }}}}</td>
                <td>N/A</td>
                <td>N/A</td>
            </tr>
            {{% endfor %}}
        </tbody>
    </table>
</body>
</html>
    """

    return render_template_string(grid_template)
