"""Whether the database answers, for the health use case; why not goes to the log, not to the answer."""

import logging

from sqlalchemy.exc import SQLAlchemyError

from core.db.session import ping
from core.db.settings import DatabaseNotConfiguredError
{{#telemetry}}
from core.observability.metrics import dependency_up
{{/telemetry}}

log = logging.getLogger(__name__)


class SqlDatabaseProbe:
    async def reachable(self) -> bool:
{{^telemetry}}
        try:
            await ping()
        except (DatabaseNotConfiguredError, SQLAlchemyError, OSError) as error:
            log.warning("the database is not reachable: %s", error)
            return False
        return True
{{/telemetry}}
{{#telemetry}}
        try:
            await ping()
        except (DatabaseNotConfiguredError, SQLAlchemyError, OSError) as error:
            log.warning("the database is not reachable: %s", error)
            dependency_up("database", False)
            return False
        dependency_up("database", True)
        return True
{{/telemetry}}
