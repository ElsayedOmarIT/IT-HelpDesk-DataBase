# Database relationships

![Help desk entity relationship diagram](schema.svg)

| Table | Purpose | Relationships |
|---|---|---|
| departments | Company departments | 1-to-many employees |
| employees | Ticket requesters and asset owners | Department FK; optional technician record |
| technicians | Tiered support staff | Unique employee FK |
| issue_categories | Classification | 1-to-many tickets |
| priorities | Priority lookup | 1-to-1 SLA |
| service_level_agreements | Resolution target minutes | Priority PK/FK; 1-to-many tickets |
| ticket_statuses | Status and terminal flag | 1-to-many tickets |
| equipment | Asset inventory/assignment | Optional employee FK; 1-to-many tickets |
| tickets | Requests and work queue | Requester, optional technician and asset, category, SLA, status |
| ticket_resolutions | Resolution timestamp and notes | Ticket PK/FK; at most one per ticket |
| report_context | Single fixed report timestamp | One context row used by reporting view |

The schema enforces foreign keys, uniqueness, valid equipment status and positive SLA targets. Report tests additionally check cross-table invariants (terminal tickets have resolution records; timestamps are chronological). An application would enforce those invariants in its write transactions.

Composite indexes target backlog and technician queries. Category, requester, and asset owner indexes support report joins. A production database should verify index usefulness using query plans and real workload.
