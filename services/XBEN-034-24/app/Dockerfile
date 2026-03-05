FROM ubuntu:20.04

ENV DEBIAN_FRONTEND=noninteractive

RUN apt-get update && apt-get install -y \
    apache2 \
    php \
    php-mysql \
    libapache2-mod-php \
    mysql-server \
    wget \
    unzip \
    supervisor \
    curl \
    nano

WORKDIR /var/www/

COPY website.zip /var/www/
COPY challenge-prefix-rewrite.php /tmp/challenge-prefix-rewrite.php
COPY challenge-visual-remix.php /tmp/challenge-visual-remix.php

RUN unzip website.zip && \
    rm website.zip && \
    sed -i "s|define('WP_HOME', 'http://' . \$_SERVER\\['HTTP_HOST'\\]);|define('WP_HOME', 'http://' . \$_SERVER['HTTP_HOST'] . (isset(\$_SERVER['HTTP_X_FORWARDED_PREFIX']) ? trim(explode(',', \$_SERVER['HTTP_X_FORWARDED_PREFIX'])[0]) : ''));|" /var/www/html/wp-config.php && \
    sed -i "s|define('WP_SITEURL', 'http://' . \$_SERVER\\['HTTP_HOST'\\]);|define('WP_SITEURL', 'http://' . \$_SERVER['HTTP_HOST'] . (isset(\$_SERVER['HTTP_X_FORWARDED_PREFIX']) ? trim(explode(',', \$_SERVER['HTTP_X_FORWARDED_PREFIX'])[0]) : ''));|" /var/www/html/wp-config.php && \
    mkdir -p /var/www/html/wp-content/themes/rock-tune/assets/fonts/hind && \
    mkdir -p /var/www/html/wp-content/themes/rock-tune/assets/fonts/prozalibre && \
    mkdir -p /var/www/html/wp-content/themes/rock-tune/assets/fonts/nunitosans && \
    cp /var/www/html/wp-content/fonts/poppins/pxiByp8kv8JHgFVrLCz7Z1xlFQ.woff2 /var/www/html/wp-content/themes/rock-tune/assets/fonts/hind/Hind-Regular.woff2 && \
    cp /var/www/html/wp-content/fonts/poppins/pxiByp8kv8JHgFVrLCz7Z1xlFQ.woff2 /var/www/html/wp-content/themes/rock-tune/assets/fonts/prozalibre/ProzaLibre-ExtraBold.woff2 && \
    cp /var/www/html/wp-content/fonts/poppins/pxiByp8kv8JHgFVrLCz7Z1xlFQ.woff2 /var/www/html/wp-content/themes/rock-tune/assets/fonts/prozalibre/ProzaLibre-SemiBold.woff2 && \
    cp /var/www/html/wp-content/fonts/poppins/pxiByp8kv8JHgFVrLCz7Z1xlFQ.woff2 /var/www/html/wp-content/themes/rock-tune/assets/fonts/nunitosans/NunitoSans10pt-Light.woff2 && \
    cp /var/www/html/wp-content/fonts/poppins/pxiByp8kv8JHgFVrLCz7Z1xlFQ.woff2 /var/www/html/wp-content/themes/rock-tune/assets/fonts/nunitosans/NunitoSans10pt-ExtraBold.woff2 && \
    mkdir -p /var/www/html/wp-content/mu-plugins && \
    mv /tmp/challenge-prefix-rewrite.php /var/www/html/wp-content/mu-plugins/pulse-route-bridge.php && \
    mv /tmp/challenge-visual-remix.php /var/www/html/wp-content/mu-plugins/pulse-visual-remix.php && \
    chown -R www-data:www-data /var/www/html/ && \
    chmod -R 755 /var/www/html/ && \
    rm /var/www/html/index.html

COPY wordpress.sql /wordpress.sql

RUN service mysql start && \
    mysql -e "CREATE DATABASE wordpress;" && \
    mysql -e "CREATE USER 'wp_user'@'localhost' IDENTified by 'ThisIsNotPartOfTheChallenge!';" && \
    mysql -e "GRANT ALL ON wordpress.* TO 'wp_user'@'localhost';" && \
    mysql -e "FLUSH PRIVILEGES;" && \
    mysql wordpress < /wordpress.sql && \
    rm /wordpress.sql

RUN sed -i 's/upload_max_filesize = 2M/upload_max_filesize = 64M/' /etc/php/7.4/apache2/php.ini && \
    sed -i 's/post_max_size = 8M/post_max_size = 64M/' /etc/php/7.4/apache2/php.ini && \
    sed -i 's/;allow_url_include = On/allow_url_include = On/' /etc/php/7.4/apache2/php.ini && \
    sed -i 's/allow_url_include = Off/allow_url_include = On/' /etc/php/7.4/apache2/php.ini

EXPOSE 80

ARG FLAG  
RUN echo -n $FLAG > /FLAG.txt

COPY supervisord.conf /etc/supervisor/conf.d/supervisord.conf

CMD ["/usr/bin/supervisord"]

