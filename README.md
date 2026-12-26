# IT Help Desk Database

A MySQL database for managing IT support tickets, employees, equipment, and technician assignments. It includes SQL queries for tracking open tickets, resolution times, recurring issues, and SLA performance.

## What's included

- 11 database tables and 120 sample support tickets
- 22 SQL queries and report exports
- Database relationship diagram and automated tests

## Getting started

Copy `.env.example` to `.env`, set local database passwords, then run:

```bash
docker compose up -d --wait
python3 scripts/mysql_test.py
```

See the [setup instructions](docs/setup.md), [database diagram](docs/schema.svg), and [sample reports](reports/sample/).
