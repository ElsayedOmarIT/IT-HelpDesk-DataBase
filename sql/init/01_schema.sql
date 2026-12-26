-- MySQL 8.4; all timestamps are UTC. Explicit identifiers ensure reproducible seed records.
CREATE TABLE departments (
  department_id INT NOT NULL PRIMARY KEY,
  department_name VARCHAR(50) NOT NULL UNIQUE
);
CREATE TABLE employees (
  employee_id INT NOT NULL PRIMARY KEY,
  department_id INT NOT NULL,
  full_name VARCHAR(100) NOT NULL,
  email VARCHAR(150) NOT NULL UNIQUE,
  job_title VARCHAR(80) NOT NULL,
  FOREIGN KEY (department_id) REFERENCES departments(department_id)
);
CREATE TABLE technicians (
  technician_id INT NOT NULL PRIMARY KEY,
  employee_id INT NOT NULL UNIQUE,
  support_tier INT NOT NULL CHECK (support_tier BETWEEN 1 AND 3),
  FOREIGN KEY (employee_id) REFERENCES employees(employee_id)
);
CREATE TABLE issue_categories (
  category_id INT NOT NULL PRIMARY KEY,
  category_name VARCHAR(80) NOT NULL UNIQUE
);
CREATE TABLE priorities (
  priority_id INT NOT NULL PRIMARY KEY,
  priority_name VARCHAR(30) NOT NULL UNIQUE
);
CREATE TABLE service_level_agreements (
  priority_id INT NOT NULL PRIMARY KEY,
  resolution_target_minutes INT NOT NULL CHECK (resolution_target_minutes > 0),
  FOREIGN KEY (priority_id) REFERENCES priorities(priority_id)
);
CREATE TABLE ticket_statuses (
  status_id INT NOT NULL PRIMARY KEY,
  status_name VARCHAR(30) NOT NULL UNIQUE,
  is_terminal INT NOT NULL CHECK (is_terminal IN (0,1))
);
CREATE TABLE equipment (
  equipment_id INT NOT NULL PRIMARY KEY,
  asset_tag VARCHAR(30) NOT NULL UNIQUE,
  asset_type VARCHAR(30) NOT NULL,
  model VARCHAR(80) NOT NULL,
  assigned_employee_id INT,
  asset_status VARCHAR(20) NOT NULL CHECK (asset_status IN ('Assigned','Spare','Repair','Retired')),
  CHECK ((asset_status = 'Assigned' AND assigned_employee_id IS NOT NULL) OR
         (asset_status <> 'Assigned' AND assigned_employee_id IS NULL)),
  FOREIGN KEY (assigned_employee_id) REFERENCES employees(employee_id)
);
CREATE TABLE tickets (
  ticket_id INT NOT NULL PRIMARY KEY,
  requester_id INT NOT NULL,
  technician_id INT,
  equipment_id INT,
  category_id INT NOT NULL,
  priority_id INT NOT NULL,
  status_id INT NOT NULL,
  subject VARCHAR(160) NOT NULL,
  description VARCHAR(500) NOT NULL,
  created_at DATETIME NOT NULL,
  FOREIGN KEY (requester_id) REFERENCES employees(employee_id),
  FOREIGN KEY (technician_id) REFERENCES technicians(technician_id),
  FOREIGN KEY (equipment_id) REFERENCES equipment(equipment_id),
  FOREIGN KEY (category_id) REFERENCES issue_categories(category_id),
  FOREIGN KEY (priority_id) REFERENCES service_level_agreements(priority_id),
  FOREIGN KEY (status_id) REFERENCES ticket_statuses(status_id)
);
CREATE TABLE ticket_resolutions (
  ticket_id INT NOT NULL PRIMARY KEY,
  resolved_at DATETIME NOT NULL,
  resolution_notes VARCHAR(500) NOT NULL,
  FOREIGN KEY (ticket_id) REFERENCES tickets(ticket_id)
);
CREATE TABLE report_context (
  context_id INT NOT NULL PRIMARY KEY CHECK (context_id = 1),
  as_of_utc DATETIME NOT NULL
);
CREATE INDEX idx_tickets_status_created ON tickets(status_id, created_at);
CREATE INDEX idx_tickets_technician_status ON tickets(technician_id, status_id);
CREATE INDEX idx_tickets_category ON tickets(category_id);
CREATE INDEX idx_tickets_requester ON tickets(requester_id);
CREATE INDEX idx_equipment_owner ON equipment(assigned_employee_id);
