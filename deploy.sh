#!/bin/sh
# Publish the checkout at /root/tamilpesu: deps, translations, static files, restart.
# Usage: ./deploy.sh   (after `git pull` or a merge into main)
set -eu
cd "$(dirname "$0")"
uv pip install -q --python .venv/bin/python -r requirements.txt
export PYTHONPATH="$PWD/packages"
.venv/bin/python manage.py compilemessages >/dev/null
.venv/bin/python manage.py collectstatic --no-input --clear >/dev/null
systemctl restart tamilpesu
sleep 8
curl -fsS -o /dev/null -w 'local /ta/ %{http_code}\n' -H 'Host: tamilpesu-in.nmmanas.com' -H 'X-Forwarded-Proto: https' http://127.0.0.1:8795/ta/
