"""Logging configuration: the shape a deployed log line comes out in.

Unit scope: structlog itself is not under test. What is under test is the two
things this package's configuration decides and that would fail silently — the
key names a deployed line carries, and what a traceback is allowed to contain.
"""

from __future__ import annotations

import json
import logging
from collections.abc import Iterator
from typing import Any

import pytest
import structlog
from gamer_shared.core.logging import configure_logging, get_logger
from gamer_shared.core.settings import SharedSettings


@pytest.fixture(autouse=True)
def _restore_logging() -> Iterator[None]:
    """``configure_logging`` owns the root handler list; hand it back afterwards."""

    root = logging.getLogger()
    handlers, level = root.handlers[:], root.level

    yield

    structlog.reset_defaults()
    root.handlers, root.level = handlers, level


def _lines(captured: str) -> list[dict[str, Any]]:
    return [json.loads(line) for line in captured.strip().splitlines()]


def test_deployed_output(capsys: pytest.CaptureFixture[str]) -> None:
    configure_logging(SharedSettings(ENV="prod"))

    get_logger("gamer_shared.test").warning("Redis get failed", key="gamer:token")
    # A library that knows nothing about structlog: Uvicorn, httpx, Authlib.
    logging.getLogger("httpx").warning(
        "HTTP Request: GET %s", "https://zitadel.example"
    )

    ours, theirs = _lines(capsys.readouterr().out)

    # Cloud Logging reads `severity` and `message` out of a structured line;
    # under any other key the line lands as an unsearchable blob.
    assert (ours["severity"], ours["message"], ours["key"]) == (
        "WARNING",
        "Redis get failed",
        "gamer:token",
    )

    # The foreign record went through the same chain, so one log stream is one
    # shape rather than ours plus whatever each library prints.
    assert theirs["severity"] == "WARNING"
    assert theirs["message"] == "HTTP Request: GET https://zitadel.example"
    assert theirs["logger"] == "httpx"


def test_secret_query_parameters_are_redacted(
    capsys: pytest.CaptureFixture[str],
) -> None:
    configure_logging(SharedSettings(ENV="prod"))

    # httpx logs every request it sends with the full URL, and some outside services take their key only there.
    logging.getLogger("httpx").info(
        "HTTP Request: GET %s",
        "https://sub.wyzie.io/quote?q=hello+there&key=wyzie-secret&limit=5",
    )
    get_logger("gamer_shared.test").warning(
        "Call failed", url="https://api.torbox.app/requestdl?token=torbox-secret"
    )

    captured = capsys.readouterr().out
    theirs, ours = _lines(captured)

    assert "secret" not in captured
    assert (
        theirs["message"]
        == "HTTP Request: GET https://sub.wyzie.io/quote?q=hello+there&key=[redacted]&limit=5"
    )
    assert ours["url"] == "https://api.torbox.app/requestdl?token=[redacted]"


def test_secret_query_parameters_are_redacted_in_span_urls() -> None:
    from opentelemetry.util.http import redact_url

    configure_logging(SharedSettings(ENV="prod"))

    assert "tmdb-secret" not in redact_url(
        "https://api.themoviedb.org/3/search/movie?query=dune&api_key=tmdb-secret"
    )


def test_tracebacks_omit_locals(capsys: pytest.CaptureFixture[str]) -> None:
    configure_logging(SharedSettings(ENV="prod"))

    try:
        access_token = "super-secret-bearer"  # noqa: F841 — the point is that it is in frame locals
        raise ValueError("boom")

    except ValueError:
        get_logger("gamer_shared.test").exception("Fetch failed")

    captured = capsys.readouterr().out

    # Frames in this package hold decrypted provider tokens and bearer tokens.
    # A traceback is the last place those should be shipped to a log sink.
    assert "super-secret-bearer" not in captured
    assert _lines(captured)[0]["exception"][0]["exc_type"] == "ValueError"


def test_uvicorn_access_log_is_silenced(capsys: pytest.CaptureFixture[str]) -> None:
    # Uvicorn attaches its own handler before the app is imported.
    logging.getLogger("uvicorn.access").addHandler(logging.StreamHandler())

    configure_logging(SharedSettings(ENV="prod"))

    logging.getLogger("uvicorn.access").info(
        '127.0.0.1 - "GET /search?api_key=secret HTTP/1.1" 200'
    )
    logging.getLogger("uvicorn.error").info("Application startup complete.")

    captured = capsys.readouterr()

    assert "api_key" not in captured.out + captured.err
    assert "Application startup complete." in captured.out
