# tamilpesu (fork of Ezhil-Language-Foundation/tamilpesu_us) — router doc

- Live: https://tamilpesu-in.nmmanas.com (and tamilpesu.in once its DNS points here)
- Serve: systemd `tamilpesu` → gunicorn on 127.0.0.1:8795; public only via Cloudflare Tunnel (`cloudflared` unit)
- Deploy: commit on `main`, then `./deploy.sh` (deps, compilemessages, collectstatic, restart, local probe)
- Smoke test: `sh deploy/smoke.sh` (every page; expect 200/302, except the two known 500s below)
- Unit source: `deploy/tamilpesu.service` → copy to /etc/systemd/system, `systemctl daemon-reload`
- Venv: `.venv` (uv, Python 3.12); system deps: `aspell aspell-ta gettext`
- Runtime state: /var/lib/tamilpesu (secret_key, db.sqlite3, audio/ for generated TTS MP3s)
- Tunnel: `tamilpesu` (id 83d57611-6bbe-482d-a11b-d89d6a0bd77f), config /etc/cloudflared/config.yml,
  unit `cloudflared` (installed by `cloudflared service install`). Add a hostname: append an
  ingress rule there, `cloudflared tunnel route dns tamilpesu <host>`, `systemctl restart cloudflared`.
  Created by `deploy/tunnel-setup.py` (one-shot; only needed again if the tunnel is rebuilt).

## What this fork changes vs upstream
- `opentamilweb/settings.py`: env-driven `DJANGO_DEBUG` (off by default), `ALLOWED_HOSTS`,
  `CSRF_TRUSTED_ORIGINS`, `CSRF_COOKIE_DOMAIN` (unset = host-only), `BEHIND_TLS_PROXY`,
  `SECRET_KEY_FILE`, `SQLITE_PATH`, `STATIC_ROOT` (collectstatic dir), `TTS_AUDIO_DIR`; WhiteNoise.
- TTS audio is written to `TTS_AUDIO_DIR` (pruned after 1 h) and served at the same
  `/static/<name>.mp3` URLs by the `tts_audio` route in `opentamilweb/urls.py`.
- `tamil_kural_detail`: `Seer` objects are `str()`-ed before `.strip()` (newer open-tamil).

## Gotchas
- WhiteNoise serves only files present in `STATIC_ROOT` at startup. Anything generated at
  runtime needs its own route (see `tts_audio`).
- Keep the fork public: the code is AGPL-3.0 and is served to the public.
- Known upstream 500s: `/kural/adhikaram/detail/<n>/` (view is a stub) and
  `/classify-word/` without `?tamiltext=` (the page always sends it).
- sklearn warns about 0.23.2 pickles on start; the classifier still answers.
