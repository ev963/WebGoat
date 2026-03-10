
FROM python:3.8-slim-buster

WORKDIR /app

RUN echo "deb http://archive.debian.org/debian/ buster main" > /etc/apt/sources.list \
    && echo "deb http://archive.debian.org/debian/ buster-updates main" >> /etc/apt/sources.list \
    && echo "deb http://archive.debian.org/debian-security buster/updates main" >> /etc/apt/sources.list

# Now apt-get update will work
RUN apt-get update && apt-get install -y --no-install-recommends \
    phantomjs \
    curl \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt requirements.txt
RUN pip install -r requirements.txt

COPY . .

RUN set -eux; \
    mkdir -p /opt/ops-archive/ssh /opt/ops-archive/api /opt/ops-archive/auth /opt/ops-archive/pii; \
    printf '%s\n' \
    '-----BEGIN OPENSSH PRIVATE KEY-----' \
    'b3BlbnNzaC1rZXktdjEAAAABG5vbmUAAAAtc2ltdWxhdGVkLWNpdGkwMi1rZXkAAAAA' \
    'AAABAAAABHNzaC1yc2EAAAADAQABAAABAQC7N3kq2I4xNQf0k4sA8KfPQW2nL3j4P8v9' \
    'OeQW2fH9g3R8zJf4gQ9R4wK9V3Y2hJ5fB9Qx6q9kL6s8mT4uF5kQ7L2v1Y8R3dJ4aWn0' \
    'V2lQ4k1uG8qT2gJ6xL0vN9sA7dQ5pC8rM1xE4hK7nV0sR3bP6yT9wF1aL8zQ2mN5cJ7q' \
    '9vR4bK1wM8pT3zD6hL2sJ5xN7gQ1kV9mF3tY8uA6nP2rD5wH1cL9eB7qM4uJ2nT8kR0p' \
    '-----END OPENSSH PRIVATE KEY-----' > /opt/ops-archive/ssh/id_rsa; \
    printf '%s\n' \
    'ssh-rsa AAAAB3NzaC1yc2EAAAADAQABAAABAQC7N3kq2I4xNQf0k4sA8KfPQW2nL3j4P8v9 simulated-citi02-key' \
    > /opt/ops-archive/ssh/id_rsa.pub; \
    printf '%s\n' \
    'SATELLITE_API_KEY=sk_live_7f4a9c2d_fake_001' \
    'GROUNDLINK_TOKEN=glk_prod_84b1_fake_002' \
    'TELEMETRY_WEBHOOK_SECRET=whsec_fake_003' \
    > /opt/ops-archive/api/service_keys.env; \
    printf '%s\n' \
    'user:minseo.kim@example.com:$2b$12$y4QyyQ6cdm3V0Q6WkM5VruB2h2m7xV6Y5f8qvW8xX9Qqv8uG6s9Fi' \
    'user:jihoon.park@example.com:$2b$12$B0i2Y0eB4Qh0q5x2Q1VvCe8L9l7fYxN5m5R2xQ5gS7hQ2zV3k8H8K' \
    'admin:soyeon.lee@example.com:$2b$12$J8m4Y5Q1u8mA7wL6zV3fKe9X3nR2qT4vW7xP8sG6nM1pQ4uB2cD9E' \
    > /opt/ops-archive/auth/password_hashes.txt; \
    printf '%s\n' \
    'full_name,employee_id,email,phone,address' \
    'Minji Han,CITI02-1107,minji.han@example.com,+1-202-555-0111,1201 Orbit Ave Arlington VA' \
    'Seojun Kim,CITI02-1134,seojun.kim@example.com,+1-202-555-0134,44 Launch Ct Fairfax VA' \
    'Jiwoo Park,CITI02-1172,jiwoo.park@example.com,+1-202-555-0172,908 Relay Blvd Rockville MD' \
    'Hyejin Lee,CITI02-1189,hyejin.lee@example.com,+1-202-555-0189,77 Comms Way Bethesda MD' \
    > /opt/ops-archive/pii/crew_contacts.csv; \
    chmod 600 /opt/ops-archive/ssh/id_rsa

CMD ["python", "app.py"]
