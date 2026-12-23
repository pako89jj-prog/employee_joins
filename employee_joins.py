# Excercise: Employee Directory JOINS

import sqlite3

conn = sqlite3.connect(":memory:")
conn.row_factory = sqlite3.Row
conn.execute("PRAGMA foregin_keys = ON")

conn.executescript("""
        CREATE TABLE departments (
            id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            city TEXT NOT NULL
        );
                   
        CREATE TABLE employees (
            id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            email TEXT,
            salary REAL,
            department_id INTEGER REFERENCES departments(id)
        );
                   
        CREATE TABLE projects (
            id INTEGER PRIMARY KEY,
            title TEXT NOT NULL,
            employee_id INTEGER REFERENCES employees(id)
        );
                   
        INSERT INTO departments VALUES
        (1, 'Engineering', 'San Francisco'),
        (2, 'Marketing', 'New York'),
        (3, 'Design', 'Austin'),
        (4, 'Legal', 'Chicago'); -- no employees assigned yet
                   
        INSERT INTO employees VALUES
        (1, 'Alice Chen', 'alice@co.com', 115000, 1),
        (2, 'Bob Martinez', 'bob@co.com', 85000, 2),
        (3, 'Carol Singh', 'carol@co.com', 98000, 1),
        (4, 'Dan Okafor', 'dan@co.com', 72000, 3),
        (5, 'Elena Petrov', 'elena@co.com', 105000, 1),
        (6, 'Frank Nguyen', 'frank@co.com', 91000, NULL); -- not in any department
                   
        INSERT INTO projects VALUES
        (1, 'API Redesign', 1),
        (2, 'Brand Campaign', 2),
        (3, 'Cloud Migration', 3),
        (4, 'UI Style Guide', 4),
        (5, 'Security Audit', 1),
        (6, 'Social Media Launch', 2);
        -- Note: employee 5 (Elena) and 6 (Frank) have not projects yet.
""")
conn.commit()

def run_query(conn, title, sql):
    print(title)
    cursor = conn.execute(sql)
    headers = [column[0] for column in cursor.description]
    print("  " + " | ".join(f"{h:<20}" for h in headers))
    for row in cursor:
        values = ("-" if v is None else v for v in row)
        print("  " + " | ".join(f"{v:<20}" for v in values))
    print()
    
# -- Query 1 --
print("Query 1: Employees with their department (INNER JOIN)")
query1 = ("""
        SELECT e.name AS employee, d.name AS department
        FROM employees e
        INNER JOIN departments d ON e.department_id = d.id
        ORDER BY d.name, e.name
""")
for row in conn.execute(query1):
    print(f" {row['employee']} - {row['department']}")
print()

# -- Query 2 --
print("Query 2: All departments, even empty ones (LEFT JOIN)")
query2 = ("""
        SELECT d.name AS department, e.name AS employee
        FROM departments d
        LEFT JOIN employees e ON e.department_id = d.id
        ORDER BY d.name, e.name 
""")
for row in conn.execute(query2):
    employee = row['employee'] or "No employees"
    print(f" {row['department']} - {employee}")
print()

# -- Query 3 --
print("Query 3: All employees and projecgs they lead (LEFT JOIN)")
query3 = ("""
        SELECT e.name AS employee, p.title AS project
        FROM employees e
        LEFT JOIN projects p ON p.employee_id = e.id 
        ORDER BY e.name, p.title
""")
for row in conn.execute(query3):
    project = row['project'] or "No project"
    print(f" {row['employee']} -> {project}")
print()

# -- Query 4 --
print("Query 4: Employees who lead no project (LEFT JOIN + IS NULL)")
query4 = (""" 
        SELECT e.name AS employee
        FROM employees e
        LEFT JOIN projects p ON p.employee_id = e.id 
        ORDER BY e.name 
""")
for row in conn.execute(query4):
    print(f" {row['employee']}")
print()

# -- Query 5 --
print("Query 5: Projects with lead and department (3 tables)")
query5 = (""" 
        SELECT p.title AS project, e.name AS lead, d.name AS department
        FROM projects p
        LEFT JOIN employees e ON p.employee_id = e.id 
        LEFT JOIN departments d ON e.department_id = d.id 
        ORDER BY p.title
""")
for row in conn.execute(query5):
    lead = row['lead'] or "No lead"
    department = row['department'] or "No department"
    print(f" {row['project']} | {lead} | {department}")
print()

conn.close()