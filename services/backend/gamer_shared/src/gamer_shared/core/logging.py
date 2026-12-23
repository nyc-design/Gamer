# gamer_shared/core/logging.py

"""Logging configuration for every Gamer backend service.

structlog does the logging. This module is only the glue that points it at the
right renderer and hooks it up to everything else already emitting records:

* **One renderer per environment** — a colourised console locally, JSON
  everywhere we deploy, keyed the way Cloud Logging reads a structured line
  (``severity`` and ``message``) so a deployed log is searchable rather than a
  wall of ``textPayload``.
* **Stdlib integration** — Uvicorn, httpx, Authlib and PyJWT all emit ordinary
  :mod:`logging` records. They are routed through the same processor chain, so
  a third-party line comes out in the same shape as one of ours instead of in
  whatever format that library happened to pick. (This is also why structlog
  rather than Loguru: Loguru replaces stdlib logging internally, which means
  bridging every one of those libraries back out of it.)
* **Trace correlation** — when OpenTelemetry is installed and a span is
  active, its ids are stamped onto the record, so a log line can be matched to
  the trace it was emitted inside.

Call sites never import structlog::

    from gamer_shared.core.logging import get_logger

    logger = get_logger(__name__)
    logger.warning("Redis get failed", key=key, error=str(exc))

Call :func:`configure_logging` once at startup. It replaces only its own
handler, so a handler installed by ``opentelemetry-instrument`` before the
process reached our code survives — order does not matter.
"""

from __future__ import annotations

import logging
import re
import sys
from typing import Any, Protocol

import structlog
from structlog.typing import EventDict, Processor, WrappedLogger


class LoggingSettings(Protocol):
    # Read-only rather than plain attributes, so a settings class narrowing
    # ``environment`` to a Literal still satisfies this.

    @property
    def log_level(self) -> str: ...

    @property
    def environment(self) -> str: ...


# Uvicorn installs its own handlers and formatter at startup. Clearing them
# lets its records propagate to the root handler configured here, instead of
# being printed twice in two different shapes.
PROPAGATE_TO_ROOT = ("uvicorn", "uvicorn.error")

# Silenced rather than routed: ``middleware.request_logs`` writes the access
# line, and Uvicorn's own would log every request a second time, query included.
UVICORN_ACCESS_LOGGER = "uvicorn.access"

# Names our root handler, so reconfiguring replaces that one and leaves any
# other handler on the root logger alone — in a deployed service that is the
# OTLP log handler installed by `opentelemetry-instrument` at process start.
HANDLER_NAME = "gamer"

# Query parameters that carry a secret. Some outside services take their key only in the URL (Wyzie as "key", TMDB as "api_key", Torbox as "token"), and a URL ends up in logs and traces: httpx logs every request it sends, an HTTP error names the URL it failed on, and the httpx instrumentation records the URL on its span. Their values are replaced in every log line, and in span URLs.
SECRET_QUERY_PARAMETERS = ("key", "api_key", "token", "access_token")
SECRET_IN_URL = re.compile(
    rf"([?&](?:{'|'.join(SECRET_QUERY_PARAMETERS)})=)[^&\s\"'\\]+", re.IGNORECASE
)


def configure_logging(settings: LoggingSettings) -> None:
    """Point structlog and the stdlib root logger at one shared pipeline.

    Idempotent, and safe to call in either order relative to OpenTelemetry
    start-up: only the handler this function installed is replaced.
    """

    shared = _shared_processors()

    structlog.configure(
        processors=[*shared, structlog.stdlib.ProcessorFormatter.wrap_for_formatter],
        logger_factory=structlog.stdlib.LoggerFactory(),
        wrapper_class=structlog.stdlib.BoundLogger,
        cache_logger_on_first_use=True,
    )

    handler = logging.StreamHandler(sys.stdout)
    handler.set_name(HANDLER_NAME)
    handler.setFormatter(
        structlog.stdlib.ProcessorFormatter(
            processors=[
                structlog.stdlib.ProcessorFormatter.remove_processors_meta,
                *_renderers(settings.environment),
            ],
            # Records from libraries never ran the chain above, so they run it
            # here — that is what makes an httpx line look like one of ours.
            # ``ExtraAdder`` only applies to them: it lifts the ``extra=`` dict
            # of a stdlib call into the event dict.
            foreign_pre_chain=[*shared, structlog.stdlib.ExtraAdder()],
        )
    )

    root = logging.getLogger()
    root.handlers = [
        existing for existing in root.handlers if existing.name != HANDLER_NAME
    ]
    root.addHandler(handler)
    root.setLevel(getattr(logging, settings.log_level.upper(), logging.INFO))

    for name in PROPAGATE_TO_ROOT:
        library_logger = logging.getLogger(name)
        library_logger.handlers = []
        library_logger.propagate = True

    access_logger = logging.getLogger(UVICORN_ACCESS_LOGGER)
    access_logger.handlers = []
    access_logger.propagate = False

    _redact_secrets_in_span_urls()


def _shared_processors() -> list[Processor]:
    """What every record gets, whoever emitted it, before it is rendered."""

    processors: list[Processor] = [
        structlog.contextvars.merge_contextvars,
        structlog.stdlib.add_logger_name,
        structlog.stdlib.add_log_level,
        structlog.processors.TimeStamper(fmt="iso", utc=True),
        structlog.processors.StackInfoRenderer(),
    ]

    trace_context = _trace_context_processor()

    if trace_context is not None:
        processors.append(trace_context)

    return processors


def _renderers(environment: str) -> list[Processor]:
    """The tail of the chain: human-readable locally, machine-readable when deployed."""

    if environment == "local":
        # ConsoleRenderer formats exceptions itself, so nothing may consume
        # ``exc_info`` ahead of it.
        return [structlog.dev.ConsoleRenderer(), _redact_secrets]

    # ``show_locals`` is off deliberately: a frame in this package can hold a
    # decrypted provider token or a bearer token, and a traceback is the last
    # place that should end up in a log sink.
    tracebacks = structlog.processors.ExceptionRenderer(
        structlog.tracebacks.ExceptionDictTransformer(show_locals=False)
    )

    return [
        tracebacks,
        _cloud_logging_keys,
        structlog.processors.JSONRenderer(),
        _redact_secrets,
    ]


def _redact_secrets(_logger: WrappedLogger, _name: str, rendered_line: Any) -> str:
    """Replace the value of every secret query parameter in a finished log line.

    Runs after the renderer, on the line as it will be written, so it covers the message, every keyword argument and a rendered traceback alike, whoever emitted the record.
    """

    return SECRET_IN_URL.sub(r"\1[redacted]", rendered_line)


def _redact_secrets_in_span_urls() -> None:
    """Have OpenTelemetry redact the same query parameters in the URLs it records on spans.

    The HTTP instrumentations already redact a short list of parameter names of their own before recording a URL; our names are added to that list. Without OpenTelemetry installed there are no spans and nothing to do.
    """

    try:
        from opentelemetry.util import http as opentelemetry_http

    except ImportError:
        return

    for parameter in SECRET_QUERY_PARAMETERS:
        if parameter not in opentelemetry_http.PARAMS_TO_REDACT:
            opentelemetry_http.PARAMS_TO_REDACT.append(parameter)


def _cloud_logging_keys(
    _logger: WrappedLogger, _name: str, event_dict: EventDict
) -> EventDict:
    """Rename the two fields Cloud Logging reads out of a structured line.

    Everything else in the record is left alone and lands in ``jsonPayload``.
    """

    level = event_dict.pop("level", None)

    if level is not None:
        event_dict["severity"] = str(level).upper()

    event = event_dict.pop("event", None)

    if event is not None:
        event_dict["message"] = event

    return event_dict


def _trace_context_processor() -> Processor | None:
    """A processor stamping the active span's ids, or ``None`` without OpenTelemetry.

    Telemetry is an optional extra, so a service that does not install it still
    logs — it just logs without trace ids.
    """

    try:
        from opentelemetry import trace

    except ImportError:
        return None

    def add_trace_context(
        _logger: WrappedLogger, _name: str, event_dict: EventDict
    ) -> EventDict:
        context = trace.get_current_span().get_span_context()

        if context.is_valid:
            event_dict["trace_id"] = format(context.trace_id, "032x")
            event_dict["span_id"] = format(context.span_id, "016x")

        return event_dict

    return add_trace_context


def get_logger(name: str) -> structlog.stdlib.BoundLogger:
    """A logger that takes its metadata as keyword arguments.

    Safe to call at import time: the returned logger binds lazily, so a module
    level ``logger = get_logger(__name__)`` still picks up whatever
    :func:`configure_logging` sets up later at startup.
    """

    return structlog.stdlib.get_logger(name)
