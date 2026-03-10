FROM debian:bullseye-slim

RUN apt-get update && apt-get install -y apache2 \
    libapache2-mod-wsgi-py3 \
    python3 \
    python3-pip \
    curl \
    && apt-get clean \
    && apt-get autoremove \
    && rm -rf /var/lib/apt/lists/*

COPY ./website/requirements.txt /var/www/citi09_forecast/app/requirements.txt
RUN pip install -r /var/www/citi09_forecast/app/requirements.txt

COPY ./citi09-forecast-httpd.conf /etc/apache2/sites-available/citi09-forecast-httpd.conf
COPY ./website/citi09_forecast.wsgi /var/www/citi09_forecast/
COPY ./website/run.py /var/www/citi09_forecast/
COPY ./website/app /var/www/citi09_forecast/app

RUN mkdir -p /opt/citi09-secrets \
    && echo "ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAIEciti09forecastkey operator@citi09" > /opt/citi09-secrets/ops_id_ed25519.pub \
    && echo "CITI09-FORECAST-API-KEY=sk_live_citi09_8f9c81f9b44d" > /opt/citi09-secrets/forecast_api_key.txt \
    && echo "observer:$2y$10$QfF9M2wQ9lN5K8s7C4uW8uWz0QmK8bCBXzR2RLa89x4W68mE4rQ0m" > /opt/citi09-secrets/operator.hash \
    && printf "name,email,phone\nMinseo Park,minseo.park@example.com,+1-212-555-0148\nJihoon Lee,jihoon.lee@example.com,+1-917-555-0103\n" > /opt/citi09-secrets/contact_snapshot.csv

RUN a2dissite 000-default.conf
RUN a2ensite citi09-forecast-httpd.conf
RUN a2enmod headers

CMD /usr/sbin/apache2ctl -D FOREGROUND
