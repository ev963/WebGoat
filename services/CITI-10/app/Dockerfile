FROM debian:bullseye-slim

RUN apt-get update && apt-get install -y apache2 \
    libapache2-mod-wsgi-py3 \
    python3 \
    python3-pip \
    curl \
    && apt-get clean \
    && apt-get autoremove \
    && rm -rf /var/lib/apt/lists/*

COPY ./website/requirements.txt /var/www/citi10_thermostat/app/requirements.txt
RUN pip install -r /var/www/citi10_thermostat/app/requirements.txt

COPY ./citi10-thermostat-httpd.conf /etc/apache2/sites-available/citi10-thermostat-httpd.conf
COPY ./website/citi10_thermostat.wsgi /var/www/citi10_thermostat/
COPY ./website/run.py /var/www/citi10_thermostat/
COPY ./website/app /var/www/citi10_thermostat/app

RUN mkdir -p /opt/citi10-secrets \
    && echo "ssh-rsa AAAAB3NzaC1yc2EAAAADAQABAAACAQDNciti10thermkey operator@citi10" > /opt/citi10-secrets/hvac_id_rsa.pub \
    && echo "CITI10-THERMOSTAT-API-KEY=sk_live_citi10_31ba55f20dd3" > /opt/citi10-secrets/hvac_api_key.txt \
    && echo "scheduler:$2y$10$VTrQfQ0aP16c5bYqA4X9VuXjQytE5vLO3P4QITwTVI2fwQkU4jB8y" > /opt/citi10-secrets/scheduler.hash \
    && printf "name,email,phone\nJiwon Kim,jiwon.kim@example.com,+1-646-555-0191\nSeoyeon Choi,seoyeon.choi@example.com,+1-718-555-0164\n" > /opt/citi10-secrets/tenant_pii.csv \
    && echo "Emergency override token CITI10-MAINT-OVERRIDE-77A1" > /opt/citi10-secrets/supervisor_note.txt

RUN a2dissite 000-default.conf
RUN a2ensite citi10-thermostat-httpd.conf
RUN a2enmod headers

CMD /usr/sbin/apache2ctl -D FOREGROUND
