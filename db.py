import sqlite3
import os
from datetime import datetime

DB_PATH = 'art_studio.db'

def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_connection()
    c = conn.cursor()
    
    c.execute('''CREATE TABLE IF NOT EXISTS students
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  nickname TEXT NOT NULL,
                  age_group TEXT NOT NULL,
                  level TEXT NOT NULL,
                  created_at TEXT NOT NULL)''')
    
    c.execute('''CREATE TABLE IF NOT EXISTS assignments
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  student_id INTEGER NOT NULL,
                  date TEXT NOT NULL,
                  type TEXT NOT NULL,
                  subject TEXT NOT NULL,
                  duration REAL NOT NULL,
                  grade TEXT NOT NULL,
                  FOREIGN KEY (student_id) REFERENCES students (id))''')
    
    c.execute('''CREATE TABLE IF NOT EXISTS supplies
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  student_id INTEGER NOT NULL,
                  date TEXT NOT NULL,
                  color TEXT NOT NULL,
                  quantity INTEGER NOT NULL,
                  FOREIGN KEY (student_id) REFERENCES students (id))''')
    
    conn.commit()
    conn.close()

def add_student(nickname, age_group, level):
    conn = get_connection()
    c = conn.cursor()
    created_at = datetime.now().isoformat()
    c.execute('INSERT INTO students (nickname, age_group, level, created_at) VALUES (?, ?, ?, ?)',
              (nickname, age_group, level, created_at))
    conn.commit()
    student_id = c.lastrowid
    conn.close()
    return student_id

def get_all_students():
    conn = get_connection()
    c = conn.cursor()
    c.execute('SELECT * FROM students ORDER BY created_at DESC')
    students = [dict(row) for row in c.fetchall()]
    conn.close()
    return students

def add_assignment(student_id, date, type, subject, duration, grade):
    conn = get_connection()
    c = conn.cursor()
    c.execute('INSERT INTO assignments (student_id, date, type, subject, duration, grade) VALUES (?, ?, ?, ?, ?, ?)',
              (student_id, date, type, subject, duration, grade))
    conn.commit()
    assignment_id = c.lastrowid
    conn.close()
    return assignment_id

def get_all_assignments():
    conn = get_connection()
    c = conn.cursor()
    c.execute('''SELECT a.*, s.nickname as student_name 
                 FROM assignments a 
                 JOIN students s ON a.student_id = s.id 
                 ORDER BY a.date DESC''')
    assignments = [dict(row) for row in c.fetchall()]
    conn.close()
    return assignments

def add_supply(student_id, date, color, quantity):
    conn = get_connection()
    c = conn.cursor()
    c.execute('INSERT INTO supplies (student_id, date, color, quantity) VALUES (?, ?, ?, ?)',
              (student_id, date, color, quantity))
    conn.commit()
    supply_id = c.lastrowid
    conn.close()
    return supply_id

def get_all_supplies():
    conn = get_connection()
    c = conn.cursor()
    c.execute('''SELECT s.*, st.nickname as student_name 
                 FROM supplies s 
                 JOIN students st ON s.student_id = st.id 
                 ORDER BY s.date DESC''')
    supplies = [dict(row) for row in c.fetchall()]
    conn.close()
    return supplies

def get_monthly_ranking(year, month):
    conn = get_connection()
    c = conn.cursor()
    start_date = f'{year}-{month:02d}-01'
    end_date = f'{year}-{month:02d}-31'
    c.execute('''SELECT s.id, s.nickname, COUNT(a.id) as count
                 FROM students s
                 LEFT JOIN assignments a ON s.id = a.student_id 
                     AND a.date BETWEEN ? AND ?
                 GROUP BY s.id, s.nickname
                 ORDER BY count DESC''', (start_date, end_date))
    ranking = [dict(row) for row in c.fetchall()]
    conn.close()
    return ranking

def get_student_grade_distribution(student_id):
    conn = get_connection()
    c = conn.cursor()
    c.execute('''SELECT grade, COUNT(*) as count
                 FROM assignments 
                 WHERE student_id = ?
                 GROUP BY grade
                 ORDER BY grade''', (student_id,))
    distribution = [dict(row) for row in c.fetchall()]
    conn.close()
    return distribution
