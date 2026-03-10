FROM debian:bullseye-slim

RUN apt-get update && apt-get install -y apache2 \
    libapache2-mod-wsgi-py3 \
    python3 \
    python3-pip \
    curl \
    && apt-get clean \
    && apt-get autoremove \
    && rm -rf /var/lib/apt/lists/*

COPY ./website/requirements.txt /var/www/playlist_hub/app/requirements.txt
RUN pip install -r /var/www/playlist_hub/app/requirements.txt

COPY ./citi08-playlist-httpd.conf /etc/apache2/sites-available/citi08-playlist-httpd.conf
COPY ./website/citi08_playlist.wsgi /var/www/playlist_hub/
COPY ./website/run.py /var/www/playlist_hub/
COPY ./website/app /var/www/playlist_hub/app
RUN chown -R www-data.www-data /var/www/playlist_hub/app/

RUN mkdir -p /opt/citi08-secrets
RUN echo "ssh-rsa AAAAB3NzaC1yc2EAAAADAQABAAABgQCyPlaylistDemoKey user@citi08" > /opt/citi08-secrets/service_id_rsa.pub
RUN echo "pl_live_5e7a0d4f9b2c1d8a6e3f" > /opt/citi08-secrets/stream_api_key.txt
RUN echo "\$2b\$12\$Hh5kV7jTqQ2W3mPp4NnR2e5Ty7L2DqVbQY1As8pJ1mL9sWcK0Z2we" > /opt/citi08-secrets/producer.hash
RUN echo "name=Hyejin Lee,email=hyejin.lee@example.com,phone=718-555-0121" > /opt/citi08-secrets/listener_pii.csv

RUN a2dissite 000-default.conf
RUN a2ensite citi08-playlist-httpd.conf
RUN a2enmod headers

CMD  /usr/sbin/apache2ctl -D FOREGROUND
