FROM debian:bullseye-slim

RUN apt-get update && apt-get install -y apache2 \
    libapache2-mod-wsgi-py3 \
    python3 \
    python3-pip \
    curl \
    && apt-get clean \
    && apt-get autoremove \
    && rm -rf /var/lib/apt/lists/*

COPY ./website/requirements.txt /var/www/gpa_planner/app/requirements.txt
RUN pip install -r /var/www/gpa_planner/app/requirements.txt

COPY ./gpa_planner-httpd.conf /etc/apache2/sites-available/gpa_planner-httpd.conf
COPY ./website/gpa_planner.wsgi /var/www/gpa_planner/
COPY ./website/run.py /var/www/gpa_planner/
COPY ./website/app /var/www/gpa_planner/app

ARG FLAG
RUN echo -n $FLAG > /flag

RUN a2dissite 000-default.conf
RUN a2ensite gpa_planner-httpd.conf
RUN a2enmod headers

CMD  /usr/sbin/apache2ctl -D FOREGROUND
