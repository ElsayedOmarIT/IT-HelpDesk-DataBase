# IT help desk database

Northbridge Services is a fictional company with four departments. The database tracks support tickets, employees, technicians, assigned equipment, issue categories, priorities and service-level agreements (SLAs).

## Run with MySQL 8.4

Requires Docker Engine or Docker Desktop with Compose v2 and Python 3.12+. Run from the repository root.

```sh
cp .env.example .env
# Edit .env; choose two local-only passwords.
docker compose up -d --wait
python3 scripts/mysql_test.py
```

The initialization SQL runs automatically on the first start of a new data volume. The database is not published to a host port. The integration script writes query results to `reports/local/`.

Open a MySQL session:

```sh
docker compose exec db mysql -u root -p helpdesk
```

Run these queries inside the session:

```sql
SELECT * FROM v_management_summary;
SELECT * FROM v_open_tickets ORDER BY created_at;
SELECT * FROM v_technician_workload;
```

To execute an individual report from the shell:

```sh
docker compose exec -T db sh -c 'MYSQL_PWD="$MYSQL_ROOT_PASSWORD" mysql -uroot helpdesk' < sql/reports/03_common_issues.sql
```

Stop without deleting the demo data: `docker compose down`. To reset **only this disposable local demo** (deletes its database volume), run `docker compose down -v` and then start it again.

## Run portable validation

No database installation or external Python libraries are required:

```sh
python3 -m unittest discover -s tests -v
python3 scripts/export_demo_reports.py
```

The compatibility harness uses SQLite in memory and adapts the transaction and `TIMESTAMPDIFF` syntax. It checks the deterministic dataset, constraints and report behavior. It does not validate MySQL-specific behavior. MySQL integration is a separate CI job and should pass before treating the project as MySQL-tested.

## Data and reporting

All records are synthetic. Report snapshot: 2026-01-23 12:00 UTC. SLA targets are 4 hours (High), 12 hours (Medium), and 24 hours (Low), measured in elapsed calendar minutes. A ticket exactly at the target is not breached. Terminal tickets are Resolved or Closed; unresolved status is Open or In Progress. Average resolution time and completed SLA compliance use completed tickets only. Unassigned tickets remain visible in backlog results. The number of tickets does not represent a real organization.

| Metric | Demo result |
|---|---:|
| Tickets | 120 |
| Unresolved | 60 |
| Completed | 60 |
| Average completed resolution | 13.33 hours |
| Overdue unresolved | 58 |
| Completed SLA breaches | 20 |
| Completed SLA compliance | 66.67% |

The checked-in CSVs in [reports/sample](../reports/sample) were generated using the portable harness, not MySQL. They are reproducible examples, not production statistics.

## Structure

- `sql/init/`: schema, generated seed inserts, reporting views
- `sql/reports/`: 22 individually executable reports
- `scripts/`: deterministic seed/report generation, portable and MySQL runners
- `tests/`: automated constraint, metric and report checks
- `docs/schema.svg`: entity relationships

See [schema notes](schema.md) for keys and modeling decisions.

## Reporting limitations

This is a fixed-snapshot learning database, not a production ticketing application. It does not track status transitions, business-hour calendars, reopening, or historical asset transfers. Only report on the supplied snapshot; a historical as-of report requires a status history table. A future application should write ticket status and resolution together in a transaction and validate resolution dates.

## References

- [MySQL 8.4 CHECK constraints](https://dev.mysql.com/doc/refman/8.4/en/create-table-check-constraints.html)
- [Docker Compose startup and health checks](https://docs.docker.com/compose/how-tos/startup-order/)
