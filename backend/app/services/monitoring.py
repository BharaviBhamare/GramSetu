"""
GramSetu Backend - Safe Application Monitoring & Audit Service

Monitors API status, latency, exceptions, AI/RAG/document/DB failures
without ever logging secrets, tokens, passwords, or private document contents.
Never crashes the main application if monitoring or audit logging fails.
"""

from collections import deque
from datetime import datetime, timezone
import logging
import re
from threading import RLock
from typing import Any, Dict, Optional
from uuid import UUID

from sqlalchemy.orm import Session


logger = logging.getLogger("gramsetu")
if not logger.handlers:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s %(message)s",
    )

_SENSITIVE_KEY_PATTERN = re.compile(
    r"(password|passwd|secret|token|authorization|api_key|apikey|cookie|jwt|aadhaar|pan)",
    re.IGNORECASE,
)


def redact_sensitive(data: Any) -> Any:
    """Recursively mask sensitive keys before logging or storing."""
    if isinstance(data, dict):
        sanitized = {}
        for key, value in data.items():
            if _SENSITIVE_KEY_PATTERN.search(str(key)):
                sanitized[key] = "[REDACTED]"
            else:
                sanitized[key] = redact_sensitive(value)
        return sanitized
    if isinstance(data, list):
        return [redact_sensitive(item) for item in data[:25]]
    if isinstance(data, str) and len(data) > 500:
        return data[:500] + "...[truncated]"
    return data


class RuntimeMonitor:
    """Lightweight thread-safe in-memory runtime metrics & recent events."""

    def __init__(self, max_events: int = 200):
        self._lock = RLock()
        self._started_at = datetime.now(timezone.utc).isoformat()
        self._total_requests = 0
        self._error_requests = 0
        self._status_counts: Dict[str, int] = {}
        self._module_failures: Dict[str, int] = {}
        self._recent_errors = deque(maxlen=max_events)
        self._recent_events = deque(maxlen=max_events)
        self._total_latency_ms = 0.0

    def record_request(
        self,
        method: str,
        path: str,
        status_code: int,
        duration_ms: float,
    ) -> None:
        try:
            with self._lock:
                self._total_requests += 1
                self._total_latency_ms += max(0.0, float(duration_ms))
                key = str(status_code)
                self._status_counts[key] = self._status_counts.get(key, 0) + 1
                if status_code >= 400:
                    self._error_requests += 1
                    self._recent_errors.append({
                        "type": "http_error",
                        "method": method,
                        "path": path,
                        "status_code": status_code,
                        "duration_ms": round(duration_ms, 2),
                        "timestamp": datetime.now(timezone.utc).isoformat(),
                    })
        except Exception:
            pass

    def record_event(
        self,
        module: str,
        event: str,
        status: str = "ok",
        details: Optional[Dict[str, Any]] = None,
    ) -> None:
        try:
            safe_details = redact_sensitive(details or {})
            entry = {
                "module": module,
                "event": event,
                "status": status,
                "details": safe_details,
                "timestamp": datetime.now(timezone.utc).isoformat(),
            }
            with self._lock:
                self._recent_events.append(entry)
                if status in ("error", "failed", "unavailable"):
                    self._module_failures[module] = (
                        self._module_failures.get(module, 0) + 1
                    )
                    self._recent_errors.append(entry)
            if status in ("error", "failed", "unavailable"):
                logger.warning("module=%s event=%s status=%s details=%s", module, event, status, safe_details)
        except Exception:
            pass

    def record_exception(
        self,
        module: str,
        error: Exception,
        context: Optional[Dict[str, Any]] = None,
    ) -> None:
        try:
            self.record_event(
                module=module,
                event=type(error).__name__,
                status="error",
                details={
                    "error_type": type(error).__name__,
                    "message": str(error)[:300],
                    **(redact_sensitive(context or {})),
                },
            )
        except Exception:
            pass

    def snapshot(self) -> Dict[str, Any]:
        with self._lock:
            avg_latency = (
                round(self._total_latency_ms / self._total_requests, 2)
                if self._total_requests > 0
                else 0.0
            )
            return {
                "started_at": self._started_at,
                "total_requests": self._total_requests,
                "error_requests": self._error_requests,
                "average_latency_ms": avg_latency,
                "status_counts": dict(self._status_counts),
                "module_failures": dict(self._module_failures),
                "recent_errors": list(self._recent_errors)[-20:],
            }


monitor = RuntimeMonitor()


def safe_audit_log(
    db: Optional[Session],
    action: str,
    entity_type: str,
    actor_user_id: Optional[UUID] = None,
    entity_id: Optional[UUID] = None,
    action_status: str = "success",
    description: Optional[str] = None,
    metadata: Optional[Dict[str, Any]] = None,
) -> None:
    """Persist a non-sensitive audit entry without ever crashing the caller."""
    if db is None:
        return
    try:
        from database.models.audit_log import AuditLog

        log_entry = AuditLog(
            actor_user_id=actor_user_id,
            action=action,
            entity_type=entity_type,
            entity_id=entity_id,
            description=(description[:500] if description else None),
            metadata_=redact_sensitive(metadata or {}),
            action_status=action_status,
        )
        db.add(log_entry)
        db.commit()
    except Exception as exc:
        try:
            db.rollback()
        except Exception:
            pass
        monitor.record_exception("audit_log", exc, {"action": action, "entity_type": entity_type})
