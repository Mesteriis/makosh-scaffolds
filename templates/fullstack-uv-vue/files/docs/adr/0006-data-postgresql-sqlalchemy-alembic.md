# 0006. Data: PostgreSQL, SQLAlchemy and Alembic

- Status: Accepted
- Date: {{year}}
- Deciders: the project's maintainers
- Supersedes: —
- Superseded by: —

## Context

The project keeps its data in a relational database. Without a decision of its own, sessions leak into endpoints and
workers, transactions are committed wherever it was convenient, and the schema changes by hand on one machine and not
on another.

## Decision

- PostgreSQL, through SQLAlchemy's async engine on asyncpg. `core/db/` holds the settings, the engine and sessions,
  the unit of work and the base of the ORM tables; nothing else imports SQLAlchemy except the contexts'
  `infrastructure/` and `migrations/` (`tests/architecture/test_import_boundaries.py` checks it).
- The settings are the `DB_*` variables, read when the database is first needed, not when a process starts; the
  address is built from them, never written as one string. Without `DB_PASSWORD` the health says `degraded`, the notes
  answer that they cannot be reached (why: in the log, and from the command line); the processes start.
- A use case runs in one unit of work. The unit of work owns the transaction: nothing is committed unless the use case
  calls `commit()`; leaving the block without it, or with an error, rolls back. Repositories never commit.
- Entry points get use cases over a unit of work, never a raw session: a request, a tick, a message or a command is
  one unit of work. Each process closes the engine when it stops.
- The schema changes only through Alembic migrations in `src/backend/migrations/`, reviewed like code; autogenerate
  is a draft. Migrations never run when the application starts: `make migrate`, or compose's one-off `migrate`
  service, which the backend's services wait for.
- `make check` needs no database: use cases run on fakes, the settings, the tables and the migrations' history are
  checked without one. `make check-integration` runs the migrations up, down and up, the repositories and the health
  against PostgreSQL in a container (testcontainers; it needs Docker).

## Consequences

- A use case that writes reads as one transaction, and a failed one leaves nothing behind.
- The notes context is the example of a context with data: its port in `domain/`, its repository and table in
  `infrastructure/`. A read-heavy flow may add a query service beside the repository, in its own record.

## Alternatives considered

- Migrations at the application's start: two replicas race, and a failed migration takes the service down with it.
- Sessions passed to endpoints: transactions spread over the handlers, and tests need a database for every case.
- An address with the password in one variable: it ends up in logs and in files that are committed.
