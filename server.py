from http.server import HTTPServer, BaseHTTPRequestHandler
import json
from urllib.parse import urlparse, parse_qs
from datetime import datetime
import db

VALID_AGE_GROUPS = {'儿童', '少年', '成人'}
VALID_LEVELS = {'基础', '提升', '进阶'}
VALID_ASSIGNMENT_TYPES = {'临摹', '写生', '创作', '色彩练习'}
VALID_GRADES = {'A', 'B', 'C', 'D'}

class RequestHandler(BaseHTTPRequestHandler):
    def _set_headers(self, content_type='application/json', status=200):
        self.send_response(status)
        self.send_header('Content-type', content_type)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.end_headers()

    def _send_json(self, data, status=200):
        self._set_headers('application/json', status)
        self.wfile.write(json.dumps(data, ensure_ascii=False).encode('utf-8'))

    def _send_html(self, content, status=200):
        self._set_headers('text/html; charset=utf-8', status)
        self.wfile.write(content.encode('utf-8'))

    def do_OPTIONS(self):
        self._set_headers()

    def do_GET(self):
        parsed = urlparse(self.path)
        path = parsed.path
        query = parse_qs(parsed.query)

        if path == '/' or path == '':
            with open('index.html', 'r', encoding='utf-8') as f:
                html = f.read()
            self._send_html(html)
        elif path == '/api/students':
            students = db.get_all_students()
            self._send_json(students)
        elif path == '/api/assignments':
            assignments = db.get_all_assignments()
            self._send_json(assignments)
        elif path == '/api/supplies':
            supplies = db.get_all_supplies()
            self._send_json(supplies)
        elif path == '/api/ranking':
            now = datetime.now()
            year = int(query.get('year', [now.year])[0])
            month = int(query.get('month', [now.month])[0])
            ranking = db.get_monthly_ranking(year, month)
            self._send_json(ranking)
        elif path == '/api/grade-distribution':
            student_id = int(query.get('student_id', [0])[0])
            distribution = db.get_student_grade_distribution(student_id)
            self._send_json(distribution)
        else:
            self._send_json({'error': 'Not Found'}, 404)

    def do_POST(self):
        parsed = urlparse(self.path)
        path = parsed.path

        content_length = int(self.headers['Content-Length'])
        post_data = self.rfile.read(content_length)
        data = json.loads(post_data.decode('utf-8'))

        if path == '/api/students':
            if data.get('age_group') not in VALID_AGE_GROUPS:
                return self._send_json({'error': f"age_group 必须是 {', '.join(VALID_AGE_GROUPS)} 之一"}, 400)
            if data.get('level') not in VALID_LEVELS:
                return self._send_json({'error': f"level 必须是 {', '.join(VALID_LEVELS)} 之一"}, 400)
            student_id = db.add_student(
                data['nickname'],
                data['age_group'],
                data['level']
            )
            self._send_json({'id': student_id, 'message': '添加成功'})
        elif path == '/api/assignments':
            if data.get('type') not in VALID_ASSIGNMENT_TYPES:
                return self._send_json({'error': f"type 必须是 {', '.join(VALID_ASSIGNMENT_TYPES)} 之一"}, 400)
            if data.get('grade') not in VALID_GRADES:
                return self._send_json({'error': f"grade 必须是 {', '.join(VALID_GRADES)} 之一"}, 400)
            duration = data.get('duration')
            if not isinstance(duration, (int, float)) or duration <= 0:
                return self._send_json({'error': 'duration 必须是正数'}, 400)
            assignment_id = db.add_assignment(
                data['student_id'],
                data['date'],
                data['type'],
                data['subject'],
                data['duration'],
                data['grade']
            )
            self._send_json({'id': assignment_id, 'message': '添加成功'})
        elif path == '/api/supplies':
            supply_id = db.add_supply(
                data['student_id'],
                data['date'],
                data['color'],
                data['quantity']
            )
            self._send_json({'id': supply_id, 'message': '添加成功'})
        else:
            self._send_json({'error': 'Not Found'}, 404)

def run(server_class=HTTPServer, handler_class=RequestHandler, port=4293):
    db.init_db()
    server_address = ('', port)
    httpd = server_class(server_address, handler_class)
    print(f'Server running on http://localhost:{port}')
    httpd.serve_forever()

if __name__ == '__main__':
    run()
