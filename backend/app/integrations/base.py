"""Modular third-party integration adapter base contract.

Strict transparency invariant:
- In `simulated` mode, adapters provide safe, deterministic sandbox responses clearly labeled as simulated.
- In `live` mode, adapters verify required official OAuth/API credentials and NEVER claim success
  when credentials or API access are missing.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from datetime import datetime, timezone
from typing import Any, Dict, List


class IntegrationAdapter(ABC):
    provider: str
    display_name: str
    category: str
    auth_method: str
    required_fields: List[str]
    docs_note: str

    def missing_credentials(self, credentials: Dict[str, Any]) -> List[str]:
        return [field for field in self.required_fields if not str(credentials.get(field) or "").strip()]

    def test_connection(self, mode: str, credentials: Dict[str, Any], config: Dict[str, Any]) -> Dict[str, Any]:
        if mode == "simulated":
            return {
                "ok": True,
                "mode": "simulated",
                "status": "connected",
                "provider": self.provider,
                "message": (
                    f"{self.display_name} is active in Simulated Mode (development sandbox). "
                    "No external accounts are modified."
                ),
                "checked_at": datetime.now(timezone.utc).isoformat(),
            }

        missing = self.missing_credentials(credentials)
        if missing:
            return {
                "ok": False,
                "mode": "live",
                "status": "unconfigured",
                "provider": self.provider,
                "missing_fields": missing,
                "message": (
                    f"{self.display_name} cannot connect in Live Mode: missing required official credentials "
                    f"({', '.join(missing)}). {self.docs_note}"
                ),
                "checked_at": datetime.now(timezone.utc).isoformat(),
            }

        return self._verify_live_connection(credentials, config)

    @abstractmethod
    def _verify_live_connection(self, credentials: Dict[str, Any], config: Dict[str, Any]) -> Dict[str, Any]:
        """Attempt live verification using official API endpoints when credentials are supplied."""

    def execute_action(
        self,
        mode: str,
        credentials: Dict[str, Any],
        action: str,
        payload: Dict[str, Any],
    ) -> Dict[str, Any]:
        if mode == "simulated":
            return self._simulate_action(action, payload)

        missing = self.missing_credentials(credentials)
        if missing:
            raise RuntimeError(
                f"Live execution blocked for {self.display_name}: missing credentials ({', '.join(missing)})."
            )
        return self._execute_live_action(credentials, action, payload)

    @abstractmethod
    def _simulate_action(self, action: str, payload: Dict[str, Any]) -> Dict[str, Any]:
        """Execute a clearly labeled simulated action for local development and testing."""

    @abstractmethod
    def _execute_live_action(
        self, credentials: Dict[str, Any], action: str, payload: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Execute an action against the official live API."""

    def fetch_metrics(self, mode: str, credentials: Dict[str, Any]) -> Dict[str, Any]:
        if mode == "simulated":
            return self._simulate_metrics()
        missing = self.missing_credentials(credentials)
        if missing:
            raise RuntimeError(
                f"Cannot sync live metrics from {self.display_name}: missing credentials ({', '.join(missing)})."
            )
        return self._fetch_live_metrics(credentials)

    @abstractmethod
    def _simulate_metrics(self) -> Dict[str, Any]:
        """Return clearly labeled simulated sync metrics."""

    @abstractmethod
    def _fetch_live_metrics(self, credentials: Dict[str, Any]) -> Dict[str, Any]:
        """Fetch live metrics via official API."""
