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


def _nonempty_text(value: object) -> bool:
    return isinstance(value, str) and bool(value.strip())


def _positive_int(value: object) -> bool:
    return type(value) is int and value > 0


def _nonnegative_int(value: object) -> bool:
    return type(value) is int and value >= 0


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
        if not all(_nonempty_text(value) for value in (self.chart_id, self.symbol, self.timeframe)):
            raise ValueError("chart_id, symbol and timeframe must be non-empty strings")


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
        if has_time:
            if not _nonnegative_int(self.time_unix_ms):
                raise ValueError("time_unix_ms must be a non-negative integer")
            if not isinstance(self.price, Decimal) or not self.price.is_finite():
                raise ValueError("price must be a finite Decimal")
        if has_x and (type(self.x_pixel) is not int or type(self.y_pixel) is not int):
            raise ValueError("pixel coordinates must be integers")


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
        if self.color is not None and not _nonempty_text(self.color):
            raise ValueError("color must be a non-empty string when supplied")
        if self.width_px is not None and not _positive_int(self.width_px):
            raise ValueError("width_px must be a positive integer")
        if not isinstance(self.line_pattern, DrawingLinePattern):
            raise ValueError("line_pattern must be a DrawingLinePattern")
        if self.fill is not None and type(self.fill) is not bool:
            raise ValueError("fill must be a boolean when supplied")
        if self.text is not None and not isinstance(self.text, str):
            raise ValueError("text must be a string when supplied")
        if self.font_size_px is not None and not _positive_int(self.font_size_px):
            raise ValueError("font_size_px must be a positive integer")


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
        if not isinstance(self.scope, ChartScope):
            raise ValueError("scope must be a ChartScope")
        if not _nonempty_text(self.owner_namespace) or not _nonempty_text(self.object_key):
            raise ValueError("owner_namespace and object_key must be non-empty strings")
        if not isinstance(self.kind, DrawingObjectKind):
            raise ValueError("kind must be a DrawingObjectKind")
        if not isinstance(self.points, tuple) or not self.points:
            raise ValueError("points must be a non-empty immutable tuple")
        if any(not isinstance(point, DrawingPoint) for point in self.points):
            raise ValueError("points must contain only DrawingPoint values")
        if not isinstance(self.style, DrawingStyle):
            raise ValueError("style must be a DrawingStyle")
        if not isinstance(self.lifecycle, DrawingLifecycle):
            raise ValueError("lifecycle must be a DrawingLifecycle")
        if not _nonempty_text(self.source_evidence_id) or not _nonempty_text(self.change_reason):
            raise ValueError("source_evidence_id and change_reason must be non-empty strings")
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
        if not isinstance(self.spec, DrawingObjectSpec):
            raise ValueError("spec must be a DrawingObjectSpec")
        if not _positive_int(self.revision):
            raise ValueError("revision must be a positive integer")
        if not _nonnegative_int(self.created_at_unix_ms) or not _nonnegative_int(
            self.updated_at_unix_ms
        ):
            raise ValueError("drawing timestamps must be non-negative integers")
        if self.updated_at_unix_ms < self.created_at_unix_ms:
            raise ValueError("updated_at_unix_ms must not precede created_at_unix_ms")


@dataclass(frozen=True, slots=True)
class DrawingError:
    code: DrawingErrorCode
    message: str
    retryable: bool = False

    def __post_init__(self) -> None:
        if not isinstance(self.code, DrawingErrorCode):
            raise ValueError("code must be a DrawingErrorCode")
        if not _nonempty_text(self.message):
            raise ValueError("message must be a non-empty string")
        if type(self.retryable) is not bool:
            raise ValueError("retryable must be a boolean")


@dataclass(frozen=True, slots=True)
class DrawingResult:
    status: DrawingStatus
    drawing: DrawingObject | None = None
    error: DrawingError | None = None

    def __post_init__(self) -> None:
        if not isinstance(self.status, DrawingStatus):
            raise ValueError("status must be a DrawingStatus")
        if self.drawing is not None and not isinstance(self.drawing, DrawingObject):
            raise ValueError("drawing must be a DrawingObject when supplied")
        if self.error is not None and not isinstance(self.error, DrawingError):
            raise ValueError("error must be a DrawingError when supplied")
        if self.status is DrawingStatus.SUCCESS:
            if self.error is not None:
                raise ValueError("SUCCESS result must not contain an error")
            return
        if self.error is None:
            raise ValueError("non-success result requires a typed error")
        expected_codes = {
            DrawingStatus.NOT_FOUND: DrawingErrorCode.NOT_FOUND,
            DrawingStatus.CONFLICT: DrawingErrorCode.CONFLICT,
            DrawingStatus.INVALID_REQUEST: DrawingErrorCode.INVALID_REQUEST,
            DrawingStatus.UNAVAILABLE: DrawingErrorCode.UNAVAILABLE,
            DrawingStatus.FAILED: DrawingErrorCode.ADAPTER_FAILURE,
        }
        if self.error.code is not expected_codes[self.status]:
            raise ValueError(f"{self.status.value} status requires its matching error code")


@dataclass(frozen=True, slots=True)
class CreateDrawingRequest:
    drawing: DrawingObjectSpec
    idempotency_key: str

    def __post_init__(self) -> None:
        if not isinstance(self.drawing, DrawingObjectSpec):
            raise ValueError("drawing must be a DrawingObjectSpec")
        if not _nonempty_text(self.idempotency_key):
            raise ValueError("idempotency_key must be a non-empty string")


@dataclass(frozen=True, slots=True)
class UpdateDrawingRequest:
    drawing: DrawingObjectSpec
    expected_revision: int
    idempotency_key: str

    def __post_init__(self) -> None:
        if not isinstance(self.drawing, DrawingObjectSpec):
            raise ValueError("drawing must be a DrawingObjectSpec")
        if not _positive_int(self.expected_revision):
            raise ValueError("expected_revision must be a positive integer")
        if not _nonempty_text(self.idempotency_key):
            raise ValueError("idempotency_key must be a non-empty string")


@dataclass(frozen=True, slots=True)
class DeleteDrawingRequest:
    scope: ChartScope
    owner_namespace: str
    object_key: str
    expected_revision: int | None
    idempotency_key: str

    def __post_init__(self) -> None:
        if not isinstance(self.scope, ChartScope):
            raise ValueError("scope must be a ChartScope")
        if not _nonempty_text(self.owner_namespace) or not _nonempty_text(self.object_key):
            raise ValueError("owner_namespace and object_key must be non-empty strings")
        if self.expected_revision is not None and not _positive_int(self.expected_revision):
            raise ValueError("expected_revision must be a positive integer when supplied")
        if not _nonempty_text(self.idempotency_key):
            raise ValueError("idempotency_key must be a non-empty string")


@dataclass(frozen=True, slots=True)
class GetDrawingRequest:
    scope: ChartScope
    owner_namespace: str
    object_key: str

    def __post_init__(self) -> None:
        if not isinstance(self.scope, ChartScope):
            raise ValueError("scope must be a ChartScope")
        if not _nonempty_text(self.owner_namespace) or not _nonempty_text(self.object_key):
            raise ValueError("owner_namespace and object_key must be non-empty strings")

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
