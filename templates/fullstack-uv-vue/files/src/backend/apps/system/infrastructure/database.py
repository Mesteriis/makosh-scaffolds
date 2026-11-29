"""Whether the database answers, for the health use case; why not goes to the log, not to the answer."""

import logging

from sqlalchemy.exc import SQLAlchemyError

from core.db.session import ping
from core.db.settings import DatabaseNotConfiguredError

log = logging.getLogger(__name__)


class SqlDatabaseProbe:
    async def reachable(self) -> bool:
        try:
            await ping()
        except (DatabaseNotConfiguredError, SQLAlchemyError, OSError) as error:
            log.warning("the database is not reachable: %s", error)
            return False
        return True
