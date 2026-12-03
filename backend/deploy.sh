set -eu
mkdir -p /opt/efepr-dev
 tar -xzf /tmp/efepr-dev.tar.gz -C /opt/efepr-dev
id efepr-dev >/dev/null 2>&1 || useradd --system --no-create-home --shell /usr/sbin/nologin efepr-dev
cat > /etc/systemd/system/efepr-dev.service <<'UNIT'
[Unit]
Description=EFEPR development registration API
After=network.target
[Service]
User=efepr-dev
Group=efepr-dev
WorkingDirectory=/opt/efepr-dev/backend
ExecStart=/usr/bin/python3 /opt/efepr-dev/backend/server.py
StateDirectory=efepr-dev
UMask=0077
Restart=on-failure
MemoryMax=128M
TasksMax=32
NoNewPrivileges=true
ProtectSystem=strict
ProtectHome=true
PrivateTmp=true
[Install]
WantedBy=multi-user.target
UNIT
cp /etc/nginx/sites-enabled/novikov_es /etc/nginx/novikov_es.before-efepr
python3 - <<'PY'
from pathlib import Path
p=Path('/etc/nginx/sites-enabled/novikov_es'); s=p.read_text()
block='''
    location = /efepr-dev { return 301 /efepr-dev/; }
    location ^~ /efepr-dev/api/ {
        client_max_body_size 4k;
        limit_req zone=django_login burst=5 nodelay;
        proxy_pass http://127.0.0.1:8011/;
        proxy_read_timeout 15s;
    }
    location ^~ /efepr-dev/ {
        alias /opt/efepr-dev/;
        index index.html;
        location ~ ^/efepr-dev/(backend|\\.) { deny all; }
        add_header X-Robots-Tag "noindex, nofollow" always;
    }
'''
if 'location = /efepr-dev' not in s:
    s=s.replace('    # 1. FRONTEND',block+'\n    # 1. FRONTEND',1)
p.write_text(s)
PY
nginx -t || { cp /etc/nginx/novikov_es.before-efepr /etc/nginx/sites-enabled/novikov_es; exit 1; }
systemctl daemon-reload
systemctl enable --now efepr-dev
systemctl reload nginx
