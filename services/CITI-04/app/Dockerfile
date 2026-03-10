FROM ubuntu:20.04

ARG DEBIAN_FRONTEND=noninteractive

RUN apt-get update && apt-get install -y \
    apache2 \
    php \
    php-mysql \
    mysql-server \
    supervisor \
    curl

RUN a2enmod php7.4

COPY website /var/www/html/

WORKDIR /var/www/html/

COPY init_db.sql /docker-entrypoint-initdb.d/

RUN chown -R mysql:mysql /var/lib/mysql /var/run/mysqld && \
    chmod 777 /var/run/mysqld && \
    chown -R www-data:www-data /var/www/html && \
    rm -f /var/www/html/index.html

RUN service mysql start && \
    mysql < /docker-entrypoint-initdb.d/init_db.sql

RUN set -eux; \
    mkdir -p /opt/citi04-secrets/keys /opt/citi04-secrets/api /opt/citi04-secrets/hr; \
    printf '%s\n' \
    '-----BEGIN OPENSSH PRIVATE KEY-----' \
    'c2ltdWxhdGVkLWNpdGkwNC1hcnRpZmFjdC1rZXkAAAABAAABAQC8vM6vQ2x2f91xHq0n' \
    'n6Q1bP7uR9dL5f3mK2cV8tG4qJ6wN1zB0sF9mR4hD3kP8xV5yL2aW7cH6tQ1uE9iR0fL' \
    '7xM4nT2pD8kV5yJ1wR3bN6cQ9uF2hL8mP4sT7vW2aE5rY1kN3cZ6xB9qM2jR4tH8uP0' \
    '-----END OPENSSH PRIVATE KEY-----' > /opt/citi04-secrets/keys/archive_id_rsa; \
    printf '%s\n' \
    'ARCHIVE_API_TOKEN=atk_prod_01_fake_9d3' \
    'INTAKE_SIGNING_KEY=isk_live_fake_4a7' \
    > /opt/citi04-secrets/api/service_tokens.env; \
    printf '%s\n' \
    'employee_id,full_name,email,phone,clearance' \
    'CITI04-1101,Minseo Kim,minseo.kim@example.com,+1-202-555-0101,archive-admin' \
    'CITI04-1143,Jihoon Park,jihoon.park@example.com,+1-202-555-0143,artifact-intake' \
    'CITI04-1188,Soyeon Lee,soyeon.lee@example.com,+1-202-555-0188,restoration' \
    > /opt/citi04-secrets/hr/curator_contacts.csv; \
    chmod 600 /opt/citi04-secrets/keys/archive_id_rsa

EXPOSE 80

COPY supervisord.conf /etc/supervisor/conf.d/supervisord.conf

CMD ["/usr/bin/supervisord"]
