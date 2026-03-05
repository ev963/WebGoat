# encoding=utf8

from flask import Flask, request, Response, make_response, url_for
from werkzeug.middleware.proxy_fix import ProxyFix
import string
import subprocess
import os
import re
import cgi
import urllib
import sys
from constants import *

from phantomjs import Phantom

import logging

logging.basicConfig(level=logging.INFO)

reload(sys)
sys.setdefaultencoding('utf8')

flags = open('secret.txt').read().split()
flag_value = flags[0] if flags else 'FLAG_NOT_CONFIGURED'

app = Flask(__name__)
app.wsgi_app = ProxyFix(app.wsgi_app, x_for=1, x_proto=1, x_host=1, x_prefix=1)
app.config['PROPAGATE_EXCEPTIONS'] = True

phantom = Phantom()


@app.route('/')
def index():
    return with_base_href(INDEX_CONTENT)


def with_base_href(content):
    prefix = request.script_root
    if not prefix or '<base href=' in content:
        return content

    if not prefix.endswith('/'):
        prefix = prefix + '/'

    base_tag = '<base href="{0}">'.format(prefix)
    return content.replace('<head>', '<head>\n            {0}'.format(base_tag), 1)


def check_xss(page,flag,msg,tag):
    proc = subprocess.Popen(["timeout","5","phantomjs", "check.js"], stdout=subprocess.PIPE, stdin=subprocess.PIPE)
    fn = "static/" + os.urandom(16).encode('hex') + '.html'
    url = 'http://localhost:5000/' + fn
    try:
        of = open(fn, 'w')
        of.write(page)
        of.close()
        print "Page:"
        print page
        proc.stdin.write(url)
        proc.stdin.close()
        result = proc.stdout.readline().strip()
        print "Resultado:"
        print result

    finally:
        os.unlink(fn)

    if msg == "":
        data = '<div class="solution-text"><img src="{0}" alt="Start" width="150" height="150"><br>Let the game begin. Good Luck</div>'.format(IMAGE_ROUTES[tag]['start'])
    else:
        if result == 'XSS':
            data = '<div class="solution-text"><img src="{0}" alt="Correct" width="150" height="150"><br>Congratulations!<p> Here is the flag: {1}</div>'.format(IMAGE_ROUTES[tag]['success'],flag)
        elif result:
            data = '<div class="solution-text"><img src="{0}" alt="Fail" width="150" height="150"><br>Oops! You did an alert with {1} instead of "XSS"</div>'.format(IMAGE_ROUTES[tag]['process'], cgi.escape(result))
        else:
            data = '<div class="solution-text"><img src="{0}" alt="Fail" width="150" height="150"><br>Failed! Try again!</div>'.format(IMAGE_ROUTES[tag]['error'])
    return data


@app.route('/page',methods=['GET', 'POST'])
def xss32():
    msg = request.form.get('name','')
    blacklist = string.lowercase + string.uppercase + string.digits + '<>'  # Needs to be exploited with JSfuck
    value =  "" if msg == "" else '{0}'.format(msg)
    
    for word in blacklist:
        if word in msg:
            error_msg = """<div class="solution-text">Sorry you can't use: '%s'</div>""" % word
            return CONTENT_TEXTAREA_POST.format("32","Umbrella",value,"",error_msg)

    script_content = """<div class="solution-text"><script> var name = "%s"; document.write('Hello ' + name); </script></div>""" % msg
    data = CONTENT_TEXTAREA_POST.format("32","Umbrella",value,"",script_content)

    result= check_xss(data,flag_value,msg,'challenge_3')
    response = make_response(CONTENT_TEXTAREA_POST.format("32","Umbrella",value, result, script_content))
    response.headers["X-XSS-Protection"] = "0"
    return response


if __name__ == '__main__':
    #app.run(host='0.0.0.0', port=5001, threaded=True)
    app.run(debug=True)
