CREATE TABLE employees (
    employee_id TEXT PRIMARY KEY,
    full_name   TEXT NOT NULL,
    role        TEXT NOT NULL,   -- 'employee' or 'hr'
    email       TEXT NOT NULL,
    phone       TEXT NOT NULL
);

CREATE TABLE leave_balances (
    employee_id TEXT REFERENCES employees,
    leave_type  TEXT NOT NULL,
    days_total  INT  NOT NULL,
    days_used   INT  NOT NULL,
    PRIMARY KEY (employee_id, leave_type)
);

INSERT INTO employees VALUES
    ('E100', 'Meera Nair',   'hr',       'meera.nair@example.com',   '+91 98765 43210'),
    ('E101', 'Arjun Rao',    'employee', 'arjun.rao@example.com',    '+91 98765 43211'),
    ('E102', 'Priya Sharma', 'employee', 'priya.sharma@example.com', '+91 98765 43212');

INSERT INTO leave_balances VALUES
    ('E100', 'annual', 20, 5),
    ('E101', 'annual', 20, 14),
    ('E102', 'annual', 20, 8);

CREATE ROLE helpdesk_ro LOGIN PASSWORD 'helpdesk_ro';
GRANT SELECT ON employees, leave_balances TO helpdesk_ro;

-- Logins. Only password hashes are stored, and helpdesk_ro can't read the table.
CREATE EXTENSION pgcrypto;

CREATE TABLE logins (
    employee_id   TEXT PRIMARY KEY REFERENCES employees,
    password_hash TEXT NOT NULL
);

INSERT INTO logins VALUES
    ('E100', crypt('meera-demo', gen_salt('bf'))),
    ('E101', crypt('arjun-demo', gen_salt('bf'))),
    ('E102', crypt('priya-demo', gen_salt('bf')));

-- Answers only yes or no, so the app never sees a hash.
CREATE FUNCTION check_login(emp_id TEXT, pass TEXT) RETURNS BOOLEAN
LANGUAGE sql SECURITY DEFINER SET search_path = public AS $$
    SELECT EXISTS (
        SELECT 1 FROM logins
        WHERE employee_id = emp_id AND password_hash = crypt(pass, password_hash)
    );
$$;
