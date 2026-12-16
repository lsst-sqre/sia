"""Run an SIA query and return the results as a VOTable."""

import asyncio
import io
import time
import uuid
from datetime import UTC, datetime, timedelta

from astropy.io.votable.tree import VOTableFile
from lsst.daf.butler import Butler
from lsst.dax.obscore import ExporterConfig, siav2
from lsst.dax.obscore.siav2 import SIAv2Parameters
from safir.sentry import duration
from structlog.stdlib import BoundLogger

from ..events import Events, SIAQueryFailed, SIAQuerySucceeded
from ..models.sia_query_params import SIAQueryParams
from ..sentry import capturing_start_span

__all__ = ["QueryService"]


class QueryService:
    """Run an SIA query and return the results as a VOTable.

    Parameters
    ----------
    butler
        Butler for this data collection.
    obscore_config
        ObsCore exporter configuration for this data collection.
    events
        Metrics events publishers.
    logger
        Logger to use.
    """

    def __init__(
        self,
        *,
        butler: Butler,
        obscore_config: ExporterConfig,
        events: Events,
        logger: BoundLogger,
    ) -> None:
        self._butler = butler
        self._obscore_config = obscore_config
        self._events = events
        self._logger = logger

    async def run_query_votable(
        self, raw_params: SIAQueryParams, query_url: str, user: str
    ) -> bytes:
        """Process the SIAv2 query and generate a VOTable (as bytes).

        Parameters
        ----------
        raw_params
            Parameters for the SIAv2 query.
        query_url
            URL the user sent the query to, which has to be reflected in the
            VOTable output.
        user
            Authenticated username for metrics events.

        Returns
        -------
        bytes
            Resulting VOTable.
        """
        start_time = time.time()
        query_id = str(uuid.uuid4())[:8]

        query_string = raw_params.to_query_description()
        params = raw_params.to_butler_parameters()

        logger = self._logger.bind(query_id=query_id, user=user)
        logger.info("SIA query started", params=params)

        with capturing_start_span("sia_query") as span:
            span.set_data("query", params)
            span.set_data("query_id", query_id)
            span.set_data("user", user)

            try:
                query_start_time = time.time()
                logger.info("Starting SIA query execution")

                # Execute the query
                (
                    table_as_votable,
                    queue_elapsed,
                    query_elapsed,
                ) = await asyncio.to_thread(
                    self._run_query,
                    params,
                    query_url,
                    query_string,
                    datetime.now(tz=UTC),
                )

                query_duration = time.time() - query_start_time
                logger.info(
                    "SIA query execution completed",
                    query_duration_seconds=round(query_duration, 3),
                )
            except Exception as e:
                query_duration = time.time() - query_start_time
                logger.warning(
                    "SIA query execution failed",
                    error=str(e),
                    query_duration_seconds=round(query_duration, 3),
                )
                # Publish failed event
                await self._events.sia_query_failed.publish(
                    SIAQueryFailed(
                        error=str(e),
                        duration=duration(span),
                        username=user,
                    )
                )
                raise

            def to_xml() -> bytes:
                with io.BytesIO() as output:
                    table_as_votable.to_xml(output)
                    return output.getvalue()

            # Convert the result to bytes. Run this in a thread pool in the
            # hope that enough of the code drops the GIL that it doesn't block
            # the main execution thread.
            conversion_start_time = time.time()
            result_start = datetime.now(tz=UTC)
            result = await asyncio.to_thread(to_xml)
            result_elapsed = datetime.now(tz=UTC) - result_start
            conversion_duration = time.time() - conversion_start_time
            total_elapsed = duration(span)

        # Publish success event
        await self._events.sia_query_succeeded.publish(
            SIAQuerySucceeded(
                username=user,
                duration=total_elapsed,
                queue_elapsed=queue_elapsed,
                query_elapsed=query_elapsed,
                result_elapsed=result_elapsed,
                rows=len(table_as_votable.get_first_table().array),
                result_size=len(result),
            )
        )

        total_duration = time.time() - start_time
        logger.info(
            "SIA query processing completed successfully",
            total_duration_seconds=round(total_duration, 3),
            query_duration_seconds=round(query_duration, 3),
            conversion_duration_seconds=round(conversion_duration, 3),
        )
        return result

    def _run_query(
        self,
        params: SIAv2Parameters,
        query_url: str,
        query_string: str,
        submitted: datetime,
    ) -> tuple[VOTableFile, timedelta, timedelta]:
        """Run the SIA query in a worker thread.

        Parameters
        ----------
        params
            Parsed SIAv2 parameters.
        query_url
            URL the user sent the query to.
        query_string
            Plain text description of the query parameters.
        submitted
            When the query was handed to the thread pool.

        Returns
        -------
        tuple
            The resulting VOTable, how long the query waited for a worker
            thread, and how long the query itself took.
        """
        start = datetime.now(tz=UTC)
        queue_elapsed = start - submitted
        votable = siav2.siav2_query(
            self._butler,
            self._obscore_config,
            params,
            query_url=query_url,
            query_string=query_string,
        )
        return votable, queue_elapsed, datetime.now(tz=UTC) - start
