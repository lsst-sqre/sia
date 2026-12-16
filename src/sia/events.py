"""App metrics events."""

from datetime import timedelta
from typing import override

from pydantic import Field
from safir.dependencies.metrics import EventMaker
from safir.metrics import EventManager, EventPayload

__all__ = [
    "BaseQueryEvent",
    "Events",
    "SIAQueryFailed",
    "SIAQuerySucceeded",
]


class BaseQueryEvent(EventPayload):
    """Common fields in all SIA query events."""

    username: str = Field(
        ..., title="Username", description="Username of authenticated user"
    )


class SIAQuerySucceeded(BaseQueryEvent):
    """Reported when a SIA query is successfully executed."""

    duration: timedelta = Field(
        ...,
        title="Query duration",
        description=(
            "Time from the start of the query span to the encoded VOTable"
            " being ready to return, including any wait for a worker thread"
        ),
    )

    queue_elapsed: timedelta | None = Field(
        None,
        title="Queue wait time",
        description=(
            "How long the query waited for a free worker thread before it"
            " started running"
        ),
    )

    query_elapsed: timedelta | None = Field(
        None,
        title="Query execution time",
        description=(
            "How long it took to run the query against the Butler and build"
            " the result table, not including any wait for a worker thread"
        ),
    )

    result_elapsed: timedelta | None = Field(
        None,
        title="Result processing time",
        description="How long it took to encode the results as a VOTable",
    )

    rows: int | None = Field(
        None, title="Row count", description="Number of rows in the output"
    )

    result_size: int | None = Field(
        None,
        title="Result size",
        description="Total size of result VOTable including XML wrapper",
    )


class SIAQueryFailed(BaseQueryEvent):
    """Reported when a SIA query fails."""

    duration: timedelta | None = Field(
        None,
        title="Query duration",
        description="Time from the start of the query span to the failure",
    )

    error: str | None = Field(None, title="Error message")


class Events(EventMaker):
    """Container for app metrics event publishers."""

    @override
    async def initialize(self, manager: EventManager) -> None:
        self.sia_query_succeeded = await manager.create_publisher(
            "sia_query_succeeded", SIAQuerySucceeded
        )
        self.sia_query_failed = await manager.create_publisher(
            "sia_query_failed", SIAQueryFailed
        )
