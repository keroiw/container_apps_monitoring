from logging import getLogger
from typing import Any, Dict, List, Optional, override

from azure.monitor.opentelemetry._configure import (
    DISABLE_LOGGING_ARG,
    DISABLE_METRICS_ARG,
    DISABLE_TRACING_ARG,
    ENABLE_LIVE_METRICS_ARG,
    _get_configurations,
    _send_attach_warning,
    _setup_instrumentations,
    _setup_live_metrics,
    _setup_logging,
    _setup_tracing,
)
from azure.monitor.opentelemetry._constants import RESOURCE_ARG, VIEWS_ARG
from azure.monitor.opentelemetry._types import ConfigurationValue
from azure.monitor.opentelemetry.exporter import AzureMonitorMetricExporter
from azure.monitor.opentelemetry.exporter._constants import (
    _AUTOCOLLECTED_INSTRUMENT_NAMES,
    _STATSBEAT_METRIC_NAME_MAPPINGS,
)
from azure.monitor.opentelemetry.exporter._generated.models import TelemetryItem
from azure.monitor.opentelemetry.exporter.export.metrics._exporter import (
    _convert_point_to_envelope,
    _handle_std_metric_envelope,
)
from opentelemetry.metrics import set_meter_provider
from opentelemetry.sdk.metrics import MeterProvider
from opentelemetry.sdk.metrics.export import DataPointT, PeriodicExportingMetricReader
from opentelemetry.sdk.metrics.view import View
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.util.instrumentation import InstrumentationScope

# Overrides _AUTOCOLLECTED_INSTRUMENT_NAMES from azure.monitor.opentelemetry.exporter._constants
_AUTOCOLLECTED_INSTRUMENT_NAMES = {
    "http.client.request.duration",
    "http.server.request.duration",
    "http.server.duration",
    "http.client.duration",
}
logger = getLogger("container_apps_logger")


class CustomAzureMonitorMetricExporter(AzureMonitorMetricExporter):
    """
    Custom Azure Monitor Metric Exporter that overrides the _point_to_envelope method.
    """

    def __init__(self, **kwargs: Any) -> None:
        super().__init__(**kwargs)

    @override
    def _point_to_envelope(  # type: ignore[override]
        self,
        point: DataPointT,
        name: str,
        resource: Optional[Resource] = None,
        scope: Optional[InstrumentationScope] = None,
    ) -> Optional[TelemetryItem]:
        # When Metrics to Log Analytics is disabled, only send Standard metrics and _OTELRESOURCE_
        if (
            not self._metrics_to_log_analytics
            and name not in _AUTOCOLLECTED_INSTRUMENT_NAMES
        ):
            return None

        # Apply statsbeat metric name mapping if this is a statsbeat exporter
        final_metric_name = name
        if self._is_sdkstats and name in _STATSBEAT_METRIC_NAME_MAPPINGS:
            final_metric_name = _STATSBEAT_METRIC_NAME_MAPPINGS[name]

        envelope = _convert_point_to_envelope(point, final_metric_name, resource, scope)
        logger.info(f"Handling metric envelope: {name}")
        # Note that Performance Counters are not counted as "Autocollected standard metrics"
        if name in _AUTOCOLLECTED_INSTRUMENT_NAMES:
            logger.info(f"Handling standard metric envelope: {name}")
            envelope = _handle_std_metric_envelope(envelope, name, point.attributes)  # type: ignore

        if envelope is not None:
            envelope.instrumentation_key = self._instrumentation_key

        # Note: no need to handle AKS Attach case since I'm running on Azure Container Apps

        return envelope


def _patched_setup_metrics(configurations: Dict[str, ConfigurationValue]):
    """Patches _setup_metrics by replacing `AzureMonitorMetricExporter` with `CustomAzureMonitorMetricExporter`."""
    resource: Resource = configurations[RESOURCE_ARG]  # type: ignore
    views: List[View] = configurations[VIEWS_ARG]  # type: ignore
    metric_exporter = CustomAzureMonitorMetricExporter(**configurations)
    reader = PeriodicExportingMetricReader(metric_exporter)
    meter_provider = MeterProvider(
        metric_readers=[reader],
        resource=resource,
        views=views,
    )
    set_meter_provider(meter_provider)


def patched_configure_azure_monitor(**kwargs) -> None:
    """Patches `configure_azure_monitor` by replacing `_setup_metrics` with `_patched_setup_metrics`."""
    _send_attach_warning()

    configurations = _get_configurations(**kwargs)

    disable_tracing = configurations[DISABLE_TRACING_ARG]
    disable_logging = configurations[DISABLE_LOGGING_ARG]
    disable_metrics = configurations[DISABLE_METRICS_ARG]
    enable_live_metrics_config = configurations[ENABLE_LIVE_METRICS_ARG]

    if enable_live_metrics_config:
        _setup_live_metrics(configurations)

    if not disable_tracing:
        _setup_tracing(configurations)

    if not disable_logging:
        _setup_logging(configurations)

    # Setup patched metrics pipeline
    if not disable_metrics:
        _patched_setup_metrics(configurations)

    _setup_instrumentations(configurations)
