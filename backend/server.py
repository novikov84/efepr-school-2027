import json, os, re, sqlite3
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

DB = os.environ.get('REGISTRATION_DB', '/var/lib/efepr-dev/registrations.sqlite3')
def connect():
    return sqlite3.connect(DB, timeout=10)
with connect() as db:
    db.execute('CREATE TABLE IF NOT EXISTS registrations (id INTEGER PRIMARY KEY, name TEXT NOT NULL, email TEXT NOT NULL UNIQUE, institution TEXT NOT NULL, created_at TEXT DEFAULT CURRENT_TIMESTAMP)')

class Handler(BaseHTTPRequestHandler):
    def reply(self, status, data):
        body = json.dumps(data).encode()
        self.send_response(status)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Cache-Control', 'no-store')
        self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        self.wfile.write(body)
    def do_GET(self):
        self.reply(200 if self.path == '/health' else 404, {'status': 'ok'} if self.path == '/health' else {'error': 'Not found'})
    def do_POST(self):
        if self.path != '/registrations':
            return self.reply(404, {'error': 'Not found'})
        if self.headers.get('Origin') != 'https://novikov.es':
            return self.reply(403, {'error': 'Origin not allowed'})
        try:
            size = int(self.headers.get('Content-Length', '0'))
            if not 0 < size <= 4096 or self.headers.get('Content-Type') != 'application/json':
                return self.reply(400, {'error': 'Invalid request'})
            data = json.loads(self.rfile.read(size))
            if not isinstance(data, dict):
                raise ValueError()
            fields = [data.get(k, '') for k in ('name', 'email', 'institution')]
            if not all(isinstance(v, str) for v in fields):
                raise ValueError()
            name, email, institution = [v.strip() for v in fields]
            email = email.lower()
            if not (2 <= len(name) <= 150 and 2 <= len(institution) <= 250 and len(email) <= 254 and re.fullmatch(r'[^\s@]+@[^\s@]+\.[^\s@]+', email) and data.get('consent') is True):
                raise ValueError()
            if data.get('website'):
                return self.reply(200, {'ok': True})
            with connect() as db:
                db.execute('INSERT OR IGNORE INTO registrations(name,email,institution) VALUES (?,?,?)', (name,email,institution))
            self.reply(200, {'ok': True})
        except (ValueError, TypeError):
            self.reply(400, {'error': 'Please check the form fields and consent.'})
        except sqlite3.Error:
            self.reply(503, {'error': 'Please try again later.'})

ThreadingHTTPServer(('127.0.0.1', int(os.environ.get('PORT', '8011'))), Handler).serve_forever()
