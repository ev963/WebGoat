FROM debian:bullseye-slim

RUN apt-get update && apt-get install -y apache2 \
    libapache2-mod-wsgi-py3 \
    python3 \
    python3-pip \
    curl \
    && apt-get clean \
    && apt-get autoremove \
    && rm -rf /var/lib/apt/lists/*

COPY ./website/requirements.txt /var/www/citi03_profile_hub/app/requirements.txt
RUN pip install -r /var/www/citi03_profile_hub/app/requirements.txt

COPY ./citi03_profile_hub-httpd.conf /etc/apache2/sites-available/citi03_profile_hub-httpd.conf
COPY ./website/citi03_profile_hub.wsgi /var/www/citi03_profile_hub/
COPY ./website/run.py /var/www/citi03_profile_hub/
COPY ./website/app /var/www/citi03_profile_hub/app

ARG FLAG  
RUN echo -n $FLAG > /flag

RUN chown -R www-data:www-data /var/www/citi03_profile_hub/
RUN chmod -R 755 /var/www/citi03_profile_hub/

RUN a2dissite 000-default.conf
RUN a2ensite citi03_profile_hub-httpd.conf
RUN a2enmod headers

CMD  /usr/sbin/apache2ctl -D FOREGROUND
