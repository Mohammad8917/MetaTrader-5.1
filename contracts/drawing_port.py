"""Neutral, side-effect-free Drawing Port contract shared by chart and MT5 adapters.

Project: MetaTrader-5.1
Module: contracts.drawing_port
Module-Version: 1.0
Author: hasanzadeh
Responsibility: Define immutable, MT5-independent drawing DTOs and adapter Protocol.
Public API: ChartScope, DrawingPoint, DrawingStyle, DrawingObjectSpec, DrawingObject,
            create/update/delete/readback requests, DrawingResult, DrawingPort.
Allowed Dependencies: Python standard library only.
Forbidden Dependencies: chart, mt5, MetaTrader5, analysis, signals, I/O, transport.
Inputs and Outputs: Immutable drawing requests and typed results; no runtime I/O.
Side Effects: None.
Failure Semantics: Invalid local DTO invariants raise ValueError; runtime failures are typed.
Tests: tests/test_stage0_governance.py drawing contract and architecture tests.
"""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from enum import StrEnum
from typing import Protocol, runtime_checkable


class DrawingObjectKind(StrEnum):
    """Vendor-neutral semantic kinds mapped to native types by the adapter."""

    LINE = "LINE"
    TREND_LINE = "TREND_LINE"
    HORIZONTAL_LINE = "HORIZONTAL_LINE"
    VERTICAL_LINE = "VERTICAL_LINE"
    RECTANGLE = "RECTANGLE"
    CHANNEL = "CHANNEL"
    TEXT = "TEXT"
    ARROW = "ARROW"
    FIBONACCI_RETRACEMENT = "FIBONACCI_RETRACEMENT"


class DrawingLifecycle(StrEnum):
    """Analytical lifecycle, not native MT5 visibility or execution state."""

    PROVISIONAL = "PROVISIONAL"
    CONFIRMED = "CONFIRMED"
    INVALIDATED = "INVALIDATED"


class DrawingLinePattern(StrEnum):
    SOLID = "SOLID"
    DASH = "DASH"
    DOT = "DOT"
    DASH_DOT = "DASH_DOT"


class DrawingStatus(StrEnum):
    SUCCESS = "SUCCESS"
    NOT_FOUND = "NOT_FOUND"
    CONFLICT = "CONFLICT"
    INVALID_REQUEST = "INVALID_REQUEST"
    UNAVAILABLE = "UNAVAILABLE"
    FAILED = "FAILED"


class DrawingErrorCode(StrEnum):
    NOT_FOUND = "NOT_FOUND"
    CONFLICT = "CONFLICT"
    INVALID_REQUEST = "INVALID_REQUEST"
    UNAVAILABLE = "UNAVAILABLE"
    ADAPTER_FAILURE = "ADAPTER_FAILURE"


@dataclass(frozen=True, slots=True)
class ChartScope:
    """Identity of the chart context to which an object belongs."""

    chart_id: str
    symbol: str
    timeframe: str

    def __post_init__(self) -> None:
        if not self.chart_id.strip() or not self.symbol.strip() or not self.timeframe.strip():
            raise ValueError("chart_id, symbol and timeframe must be non-empty")


@dataclass(frozen=True, slots=True)
class DrawingPoint:
    """One anchor in exactly one coordinate space: time/price or pixel x/y."""

    time_unix_ms: int | None = None
    price: Decimal | None = None
    x_pixel: int | None = None
    y_pixel: int | None = None

    def __post_init__(self) -> None:
        has_time = self.time_unix_ms is not None
        has_price = self.price is not None
        has_x = self.x_pixel is not None
        has_y = self.y_pixel is not None
        if has_time != has_price or has_x != has_y or has_time == has_x:
            raise ValueError(
                "a point must contain exactly one complete pair: time/price or pixel x/y"
            )
        if self.time_unix_ms is not None and self.time_unix_ms < 0:
            raise ValueError("time_unix_ms must be non-negative")
        if self.price is not None and not self.price.is_finite():
            raise ValueError("price must be finite")


@dataclass(frozen=True, slots=True)
class DrawingStyle:
    """Small vendor-neutral style vocabulary; native property mapping stays in adapter."""

    color: str | None = None
    width_px: int | None = None
    line_pattern: DrawingLinePattern = DrawingLinePattern.SOLID
    fill: bool | None = None
    text: str | None = None
    font_size_px: int | None = None

    def __post_init__(self) -> None:
        if self.color is not None and not self.color.strip():
            raise ValueError("color must be non-empty when supplied")
        if self.width_px is not None and self.width_px < 1:
            raise ValueError("width_px must be positive")
        if self.font_size_px is not None and self.font_size_px < 1:
            raise ValueError("font_size_px must be positive")


@dataclass(frozen=True, slots=True)
class DrawingObjectSpec:
    """Desired state of one application-owned drawing object."""

    scope: ChartScope
    owner_namespace: str
    object_key: str
    kind: DrawingObjectKind
    points: tuple[DrawingPoint, ...]
    style: DrawingStyle
    lifecycle: DrawingLifecycle
    source_evidence_id: str
    change_reason: str
    schema_version: str = "1.0"

    def __post_init__(self) -> None:
        if not self.owner_namespace.strip() or not self.object_key.strip():
            raise ValueError("owner_namespace and object_key must be non-empty")
        if not self.points:
            raise ValueError("at least one drawing point is required")
        if not self.source_evidence_id.strip() or not self.change_reason.strip():
            raise ValueError("source_evidence_id and change_reason must be non-empty")
        if self.schema_version != "1.0":
            raise ValueError("unsupported drawing contract schema_version")


@dataclass(frozen=True, slots=True)
class DrawingObject:
    """Adapter readback of an application-owned native drawing object."""

    spec: DrawingObjectSpec
    revision: int
    created_at_unix_ms: int
    updated_at_unix_ms: int

    def __post_init__(self) -> None:
        if self.revision < 1:
            raise ValueError("revision must be positive")
        if self.created_at_unix_ms < 0 or self.updated_at_unix_ms < self.created_at_unix_ms:
            raise ValueError("drawing timestamps are invalid")


@dataclass(frozen=True, slots=True)
class DrawingError:
    code: DrawingErrorCode
    message: str
    retryable: bool = False


@dataclass(frozen=True, slots=True)
class DrawingResult:
    status: DrawingStatus
    drawing: DrawingObject | None = None
    error: DrawingError | None = None

    def __post_init__(self) -> None:
        if self.status is DrawingStatus.SUCCESS and self.error is not None:
            raise ValueError("SUCCESS result must not contain an error")
        if self.status is not DrawingStatus.SUCCESS and self.error is None:
            raise ValueError("non-success result requires a typed error")
        if self.status is DrawingStatus.NOT_FOUND and self.error is not None:
            if self.error.code is not DrawingErrorCode.NOT_FOUND:
                raise ValueError("NOT_FOUND status requires NOT_FOUND error code")
        if self.status is DrawingStatus.CONFLICT and self.error is not None:
            if self.error.code is not DrawingErrorCode.CONFLICT:
                raise ValueError("CONFLICT status requires CONFLICT error code")
        if self.status is DrawingStatus.UNAVAILABLE and self.error is not None:
            if self.error.code is not DrawingErrorCode.UNAVAILABLE:
                raise ValueError("UNAVAILABLE status requires UNAVAILABLE error code")


@dataclass(frozen=True, slots=True)
class CreateDrawingRequest:
    drawing: DrawingObjectSpec
    idempotency_key: str

    def __post_init__(self) -> None:
        if not self.idempotency_key.strip():
            raise ValueError("idempotency_key must be non-empty")


@dataclass(frozen=True, slots=True)
class UpdateDrawingRequest:
    drawing: DrawingObjectSpec
    expected_revision: int
    idempotency_key: str

    def __post_init__(self) -> None:
        if self.expected_revision < 1 or not self.idempotency_key.strip():
            raise ValueError("expected_revision and idempotency_key must be valid")


@dataclass(frozen=True, slots=True)
class DeleteDrawingRequest:
    scope: ChartScope
    owner_namespace: str
    object_key: str
    expected_revision: int | None
    idempotency_key: str

    def __post_init__(self) -> None:
        if not self.owner_namespace.strip() or not self.object_key.strip():
            raise ValueError("owner_namespace and object_key must be non-empty")
        if self.expected_revision is not None and self.expected_revision < 1:
            raise ValueError("expected_revision must be positive when supplied")
        if not self.idempotency_key.strip():
            raise ValueError("idempotency_key must be non-empty")


@dataclass(frozen=True, slots=True)
class GetDrawingRequest:
    scope: ChartScope
    owner_namespace: str
    object_key: str

    def __post_init__(self) -> None:
        if not self.owner_namespace.strip() or not self.object_key.strip():
            raise ValueError("owner_namespace and object_key must be non-empty")


@runtime_checkable
class DrawingPort(Protocol):
    """In-process request/response port; this is not transport or an MT5 adapter.

    Implementations MUST:
    - scope each operation by chart_id, symbol, timeframe, owner_namespace and object_key;
    - mutate/delete only objects owned by the supplied owner_namespace;
    - preserve user-created and other-application objects without modification;
    - make create/update/delete retries idempotent for a documented retention window:
      same key + same request returns the same logical outcome; same key + different
      request returns CONFLICT;
    - use expected_revision for optimistic concurrency on update and optional guarded delete;
    - return NOT_FOUND for update/readback of missing objects; update must never silently create;
    - treat deletion of an already absent application-owned object as idempotent SUCCESS;
    - return UNAVAILABLE when no concrete adapter is configured; never report fake success;
    - map native failures to typed, sanitized errors without leaking credentials or internals.

    The composition root injects an implementation into chart. Neither chart nor the
    adapter package imports the other's implementation. Adapter-specific idempotency
    retention and native limitations must be documented and tested by the adapter owner.
    """

    def create(self, request: CreateDrawingRequest) -> DrawingResult:
        """Create an application-owned object or return its idempotent result."""
        ...

    def update(self, request: UpdateDrawingRequest) -> DrawingResult:
        """Update an existing object only when its expected revision matches."""
        ...

    def delete(self, request: DeleteDrawingRequest) -> DrawingResult:
        """Delete only the named application-owned object; repeated deletion succeeds."""
        ...

    def get(self, request: GetDrawingRequest) -> DrawingResult:
        """Read back current native object state without mutating it."""
        ...
