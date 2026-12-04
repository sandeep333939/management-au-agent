"""OpenTelemetry tracing setup for FastAPI."""

from fastapi import FastAPI
from opentelemetry import trace
from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider

from management_au_agent.core.config import get_settings
from management_au_agent.core.logging import get_logger

logger = get_logger(__name__)


def configure_telemetry(app: FastAPI) -> None:
    """Attach OpenTelemetry instrumentation when OTEL_ENABLED is true."""
    settings = get_settings()
    if not settings.otel_enabled:
        logger.debug("OpenTelemetry disabled via configuration")
        return

    resource = Resource.create({"service.name": settings.otel_service_name})
    provider = TracerProvider(resource=resource)
    trace.set_tracer_provider(provider)
    FastAPIInstrumentor.instrument_app(app)
    logger.info("OpenTelemetry FastAPI instrumentation enabled")

