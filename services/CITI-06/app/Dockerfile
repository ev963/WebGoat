FROM debian:bullseye-slim

RUN apt-get update && apt-get install -y apache2 \
    libapache2-mod-wsgi-py3 \
    python3 \
    python3-pip \
    curl \
    && apt-get clean \
    && apt-get autoremove \
    && rm -rf /var/lib/apt/lists/*

COPY ./citi06-printer-httpd.conf /etc/apache2/sites-available/citi06-printer-httpd.conf

COPY ./website/requirements.txt /var/www/printer_console/app/requirements.txt
RUN pip install -r /var/www/printer_console/app/requirements.txt

COPY ./website/citi06_printer.wsgi /var/www/printer_console/
COPY ./website/run.py /var/www/printer_console/
COPY ./website/app /var/www/printer_console/app

COPY ./internal/requirements.txt /var/www/internal_spool/app/requirements.txt
RUN pip install -r /var/www/internal_spool/app/requirements.txt

COPY ./internal/citi06_internal_printer.wsgi /var/www/internal_spool/
COPY ./internal/run.py /var/www/internal_spool/
COPY ./internal/app /var/www/internal_spool/app

RUN mkdir -p /opt/printer-secrets
RUN echo "ssh-rsa AAAAB3NzaC1yc2EAAAADAQABAAABgQDGfakeCiti06PrinterKey user@citi06" > /opt/printer-secrets/id_rsa.pub
RUN echo "prt_live_84f8a5f9d6c1f3e2b1a0" > /opt/printer-secrets/api_token.txt
RUN echo "\$2b\$12\$CTq8j2Z7j0uA4fb2bJXch.3Jq1mC2zY8k1mYoyS0mXjN6n4u5uV3e" > /opt/printer-secrets/operator.hash
RUN echo "name=Jisoo Han,email=jisoo.han@example.com,phone=212-555-0174" > /opt/printer-secrets/customer_pii.csv

RUN a2dissite 000-default.conf
RUN a2ensite citi06-printer-httpd.conf
RUN a2enmod headers

CMD  /usr/sbin/apache2ctl -D FOREGROUND
