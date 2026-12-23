"""
Share the site with a client through a temporary Cloudflare "quick tunnel".

    .venv\\Scripts\\python.exe tools\\preview_server.py

Prints a public https://....trycloudflare.com address that works while this process runs.
Ctrl+C stops it. Not for production: Django runs with DEBUG off on a copy of the database,
no email is sent, search engines are told not to index it and the admin path is random.
"""

import mimetypes
import os
import re
import secrets
import shutil
import sqlite3
import subprocess
import sys
import threading
from pathlib import Path
from socketserver import ThreadingMixIn
from wsgiref.simple_server import WSGIRequestHandler, WSGIServer, make_server
from wsgiref.util import FileWrapper

BASE_DIR = Path(__file__).resolve().parent.parent
PREVIEW_DIR = BASE_DIR / '.cache' / 'preview'
PORT = int(os.getenv('PREVIEW_PORT', '8765'))

# The Windows registry can map these wrongly, and nosniff then makes browsers reject them.
for content_type, suffix in (
    ('text/css', '.css'), ('text/javascript', '.js'), ('image/svg+xml', '.svg'),
    ('image/webp', '.webp'), ('image/avif', '.avif'), ('font/woff2', '.woff2'),
):
    mimetypes.add_type(content_type, suffix)


def configure():
    # Set before Django loads: real environment variables win over .env.
    os.environ.update({
        'DJANGO_SETTINGS_MODULE': 'rilacnm.settings',
        'DJANGO_DEBUG': '0',
        'DJANGO_SECRET_KEY': secrets.token_urlsafe(64),
        'DJANGO_ALLOWED_HOSTS': '.trycloudflare.com,localhost,127.0.0.1',
        'DJANGO_CSRF_TRUSTED_ORIGINS': 'https://*.trycloudflare.com',
        'DJANGO_TRUSTED_PROXY_COUNT': '1',
        'DJANGO_ADMIN_URL': f'admin-{secrets.token_hex(12)}/',
        'DJANGO_SQLITE_PATH': str(PREVIEW_DIR / 'db.sqlite3'),
        'DJANGO_STATIC_ROOT': str(PREVIEW_DIR / 'static'),
        'DJANGO_PRIVATE_MEDIA_ROOT': str(PREVIEW_DIR / 'private'),
        'DJANGO_CACHE_DIR': str(PREVIEW_DIR / 'cache'),
        'EMAIL_HOST': '',
        'SHOW_SAMPLE_REVIEWS': '1',
    })


def copy_database():
    source = sqlite3.connect(BASE_DIR / 'db.sqlite3')
    target = sqlite3.connect(PREVIEW_DIR / 'db.sqlite3')
    try:
        source.backup(target)
    finally:
        source.close()
        target.close()


def build_app():
    import django
    django.setup()

    from django.conf import settings
    from django.core.exceptions import SuspiciousFileOperation
    from django.core.management import call_command
    from django.core.wsgi import get_wsgi_application
    from django.utils._os import safe_join

    call_command('collectstatic', interactive=False, clear=True, verbosity=0)
    django_app = get_wsgi_application()
    roots = ((settings.STATIC_URL, settings.STATIC_ROOT), (settings.MEDIA_URL, settings.MEDIA_ROOT))

    def app(environ, start_response):
        def start(status, headers, exc_info=None):
            headers.append(('X-Robots-Tag', 'noindex, nofollow'))
            return start_response(status, headers, exc_info)

        # WSGI hands over the path as latin-1; the bytes themselves are UTF-8.
        path = environ.get('PATH_INFO', '').encode('latin-1').decode('utf-8', 'replace')
        for prefix, root in roots:
            if not path.startswith(prefix):
                continue
            try:
                file = Path(safe_join(root, path[len(prefix):]))
                found = file.is_file()
            except (SuspiciousFileOperation, ValueError, OSError):
                found = False
            if not found:
                start('404 Not Found', [('Content-Type', 'text/plain')])
                return [b'Not found']
            start('200 OK', [
                ('Content-Type', mimetypes.guess_type(file.name)[0] or 'application/octet-stream'),
                ('Content-Length', str(file.stat().st_size)),
                ('Cache-Control', 'public, max-age=300'),
                ('X-Content-Type-Options', 'nosniff'),
            ])
            return FileWrapper(file.open('rb'))
        return in_pieces(django_app(environ, start))

    return app


def in_pieces(result, size=64 * 1024):
    """wsgiref on Windows resets the connection when one write is over about 1 MB (the spec-sheet
    PDFs are 1.2 MB), so large bodies go out in 64 KB pieces. Production servers do not need this."""
    try:
        for chunk in result:
            for start in range(0, len(chunk), size):
                yield chunk[start:start + size]
    finally:
        if hasattr(result, 'close'):
            result.close()


class Server(ThreadingMixIn, WSGIServer):
    daemon_threads = True
    request_queue_size = 64


class QuietHandler(WSGIRequestHandler):
    def log_message(self, *args):
        pass


def start_tunnel():
    executable = shutil.which('cloudflared')
    if not executable:
        sys.exit('cloudflared is not installed or not on PATH.')
    process = subprocess.Popen(
        [executable, 'tunnel', '--no-autoupdate', '--url', f'http://127.0.0.1:{PORT}'],
        stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding='utf-8', errors='replace',
    )

    def follow():
        with open(PREVIEW_DIR / 'cloudflared.log', 'w', encoding='utf-8') as log:
            for line in process.stdout:
                log.write(line)
                log.flush()
                match = re.search(r'https://(?!api\.)[a-z0-9-]+\.trycloudflare\.com', line)
                if match:
                    (PREVIEW_DIR / 'url.txt').write_text(match[0], encoding='utf-8')
                    print(f'\nPublic address: {match[0]}\nKeep this window open. Ctrl+C stops it.\n',
                          flush=True)
        print(f'The tunnel stopped; see {PREVIEW_DIR / "cloudflared.log"}', flush=True)

    threading.Thread(target=follow, daemon=True).start()
    return process


def main():
    PREVIEW_DIR.mkdir(parents=True, exist_ok=True)
    if '--no-tunnel' not in sys.argv:
        (PREVIEW_DIR / 'url.txt').unlink(missing_ok=True)
    sys.path.insert(0, str(BASE_DIR))
    configure()
    copy_database()
    app = build_app()
    # Bound to this computer only: visitors can reach it only through the tunnel.
    with make_server('127.0.0.1', PORT, app, server_class=Server, handler_class=QuietHandler) as server:
        # --no-tunnel: the tunnel runs on its own (`cloudflared tunnel --url http://127.0.0.1:8765`), so
        # restarting this server after a code change keeps the same public address
        tunnel = None if '--no-tunnel' in sys.argv else start_tunnel()
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
        finally:
            if tunnel:
                tunnel.terminate()
                (PREVIEW_DIR / 'url.txt').unlink(missing_ok=True)


if __name__ == '__main__':
    main()
