"""Sentry integration helpers."""

import re
from collections.abc import Callable, Generator
from contextlib import contextmanager
from datetime import UTC, datetime
from re import Pattern
from typing import Any

import sentry_sdk
from safir.sentry import SentryConfig, initialize_sentry, should_enable_sentry
from sentry_sdk.traces import Span
from sentry_sdk.types import Event, Hint

__all__ = ["capturing_start_span", "enable_sentry"]


def _filter_usage_errors(event: Event, hint: Hint) -> Event | None:
    """Filter out ValueError and UsageFaultError errors from Sentry events.

    This is installed as an event processor rather than a ``before_send``
    handler because `safir.sentry.initialize_sentry` sets ``before_send``
    itself. Event processors run before ``before_send``, so events that are
    not dropped here are still passed to Safir's handler.
    """
    if "exc_info" in hint:
        exc_type, _, _ = hint["exc_info"]
        if exc_type is ValueError or exc_type.__name__ == "UsageFaultError":
            return None

    if event.get("level") == "error":
        extra_data = event.get("extra", {})
        if extra_data.get("error_type") == "UsageFaultError":
            return None

        logentry = event.get("logentry")
        if logentry is not None:
            message = logentry.get("message", "")
            if isinstance(message, str) and "UsageFaultError" in message:
                return None

    return event


def _make_traces_sampler(
    original_rate: float,
    exclude_patterns: list[str | Pattern] | None = None,
) -> Callable[[dict[str, Any]], float]:
    """Create a traces sampler that excludes certain paths from sampling.

    This function creates a sampler that will return 0.0 (no sampling) for
    paths that match any of the provided patterns, and the original sample
    rate for all other paths.

    Parameters
    ----------
    original_rate
        The original sample rate.
    exclude_patterns
        A list of patterns to exclude from sampling. (string or compiled
        regex)

    Returns
    -------
    typing.Callable
        The traces sampler.

    """
    if exclude_patterns is None:
        exclude_patterns = []

    def traces_sampler(context: dict[str, Any]) -> float:
        """Determine the sample rate for a trace.

        Parameters
        ----------
        context
            The Sentry context.

        Returns
        -------
        float
            The sample rate.
        """
        asgi_scope = context.get("asgi_scope")
        if not asgi_scope:
            return original_rate

        path = asgi_scope.get("path", "")

        for pattern in exclude_patterns:
            if isinstance(pattern, Pattern):
                if pattern.match(path):
                    return 0.0
            elif path == pattern:
                return 0.0

        return original_rate

    return traces_sampler


def enable_sentry(release: str) -> None:
    """Enable Sentry telemetry.

    This uses `safir.sentry.initialize_sentry`, so it gets Safir's defaults
    for what data is sent to Sentry and for creating events from logged
    errors. In addition, it filters out errors caused by bad user input and
    excludes the health check routes from trace sampling.

    Parameters
    ----------
    release
        The version of this application that should be sent with every Sentry
        event. For most Safir applications, you should pass the value in
        ``<package>.__version__``.
    """
    if not should_enable_sentry():
        return

    config = SentryConfig()
    sampler = _make_traces_sampler(
        original_rate=config.traces_sample_rate,
        exclude_patterns=["/", re.compile(r"^/healthcheck(/.*)?$")],
    )
    sentry_sdk.get_global_scope().add_event_processor(_filter_usage_errors)
    initialize_sentry(release=release, traces_sampler=sampler)


@contextmanager
def capturing_start_span(op: str, **kwargs: Any) -> Generator[Span]:
    """Start a span, set the start time in the context and capture errors.

    The span name defaults to the operation. Any other keyword arguments are
    passed to `sentry_sdk.start_span`.
    """
    kwargs.setdefault("name", op)
    attributes = {"sentry.op": op, **kwargs.pop("attributes", {})}
    with sentry_sdk.start_span(attributes=attributes, **kwargs) as span:
        # Spans that aren't sampled have no start time.
        started_at = span.start_timestamp or datetime.now(tz=UTC)
        context = {"phase": op, "started_at": started_at}
        sentry_sdk.get_isolation_scope().set_context("phase", context)
        sentry_sdk.get_isolation_scope().set_tag("phase", op)

        span.set_attribute("started_at", started_at.isoformat())

        try:
            yield span
        except ValueError:
            # Don't capture ValueError exceptions - just re-raise them
            raise
        except Exception as e:
            if type(e).__name__ == "UsageFaultError":
                raise
            sentry_sdk.capture_exception(e)
            raise
        finally:
            sentry_sdk.get_isolation_scope().remove_context("phase")
            sentry_sdk.get_isolation_scope().remove_tag("phase")
