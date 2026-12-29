"""Clinic wait-time demo. Local prototype only; not for production use."""
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlparse
import json, sqlite3
from pathlib import Path

DB = Path(__file__).with_name('clinic.db')
HOST, PORT = '127.0.0.1', 8000


def connect():
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    return con


def init_db():
    with connect() as con:
        con.execute('''CREATE TABLE IF NOT EXISTS clinic_status (
            id INTEGER PRIMARY KEY CHECK (id = 1),
            is_open INTEGER NOT NULL,
            queue_count INTEGER,
            avg_minutes INTEGER,
            updated_at TEXT DEFAULT CURRENT_TIMESTAMP
        )''')


def calculate_status(row):
    if row is not None and not row['is_open']:
        return {'status': 'closed', 'message': 'The clinic is currently closed.', 'wait_minutes': None, 'updated_at': row['updated_at']}
    if row is None or row['queue_count'] is None or row['avg_minutes'] is None:
        return {'status': 'no_data', 'message': 'Wait-time information is not available right now.', 'wait_minutes': None, 'updated_at': None}
    wait = row['queue_count'] * row['avg_minutes']
    return {'status': 'open', 'message': ('No current queue. You may be seen soon.' if wait == 0 else f'Estimated wait: about {wait} minutes.'), 'wait_minutes': wait, 'updated_at': row['updated_at']}


class Handler(BaseHTTPRequestHandler):
    def send_json(self, code, payload):
        data = json.dumps(payload).encode()
        self.send_response(code)
        self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.send_header('Content-Length', str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if urlparse(self.path).path == '/api/status':
            with connect() as con:
                row = con.execute('SELECT * FROM clinic_status WHERE id=1').fetchone()
            self.send_json(200, calculate_status(row))
            return
        if urlparse(self.path).path == '/':
            page = Path(__file__).with_name('index.html').read_bytes()
            self.send_response(200)
            self.send_header('Content-Type', 'text/html; charset=utf-8')
            self.send_header('Content-Length', str(len(page)))
            self.end_headers()
            self.wfile.write(page)
            return
        self.send_json(404, {'error': 'Not found'})

    def do_POST(self):
        if urlparse(self.path).path != '/api/admin/status':
            self.send_json(404, {'error': 'Not found'})
            return
        try:
            size = int(self.headers.get('Content-Length', '0'))
            data = json.loads(self.rfile.read(size))
            is_open = bool(data['is_open'])
            queue = int(data['queue_count'])
            avg = int(data['avg_minutes'])
            if queue < 0 or avg < 0 or queue > 500 or avg > 240:
                raise ValueError('Values are outside the allowed demo range.')
        except (ValueError, KeyError, TypeError, json.JSONDecodeError) as exc:
            self.send_json(400, {'error': f'Invalid input: {exc}'})
            return
        with connect() as con:
            con.execute('''INSERT INTO clinic_status(id,is_open,queue_count,avg_minutes,updated_at)
                VALUES(1,?,?,?,CURRENT_TIMESTAMP)
                ON CONFLICT(id) DO UPDATE SET is_open=excluded.is_open,
                queue_count=excluded.queue_count, avg_minutes=excluded.avg_minutes,
                updated_at=CURRENT_TIMESTAMP''', (int(is_open), queue, avg))
            row = con.execute('SELECT * FROM clinic_status WHERE id=1').fetchone()
        self.send_json(200, {'saved': True, 'status': calculate_status(row)})


def main():
    init_db()
    print(f'Clinic wait-time demo running at http://{HOST}:{PORT}')
    print('Demo only: admin update endpoint has no authentication. Do not expose to the internet.')
    HTTPServer((HOST, PORT), Handler).serve_forever()

if __name__ == '__main__':
    main()
