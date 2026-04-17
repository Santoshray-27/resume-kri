"""
Provider Health Tracker with Circuit Breaker Pattern

Tracks LLM provider failures and automatically skips providers
that have failed repeatedly within a configurable time window.

States:
  CLOSED    - Provider healthy, requests flow normally
  OPEN      - Provider failing, skip all requests
  HALF_OPEN - Cooldown expired, allow one test request

Thread-safe via simple dict operations (single-process FastAPI).
"""

from __future__ import annotations

import time
from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, List, Optional

from utils.logger import logger


class CircuitState(str, Enum):
    CLOSED = "closed"       # Healthy — requests go through
    OPEN = "open"           # Unhealthy — skip this provider
    HALF_OPEN = "half_open" # Testing — allow one request through


@dataclass
class ProviderCircuit:
    """Tracks the health state of a single provider"""
    provider_name: str
    state: CircuitState = CircuitState.CLOSED
    failure_timestamps: List[float] = field(default_factory=list)
    last_failure_time: float = 0.0
    last_success_time: float = 0.0
    consecutive_failures: int = 0
    total_failures: int = 0
    total_successes: int = 0
    opened_at: float = 0.0  # When the circuit was opened


class ProviderHealthTracker:
    """
    Manages circuit breakers for all LLM providers.
    
    Configuration:
        failure_threshold: Number of failures within window to trip the circuit
        window_seconds: Time window for counting failures
        cooldown_seconds: How long to wait before trying a failed provider again
    """

    def __init__(
        self,
        failure_threshold: int = 3,
        window_seconds: int = 300,   # 5 minutes
        cooldown_seconds: int = 120, # 2 minutes
    ):
        self.failure_threshold = failure_threshold
        self.window_seconds = window_seconds
        self.cooldown_seconds = cooldown_seconds
        self._circuits: Dict[str, ProviderCircuit] = {}

    def _get_circuit(self, provider_name: str) -> ProviderCircuit:
        """Get or create circuit for a provider"""
        if provider_name not in self._circuits:
            self._circuits[provider_name] = ProviderCircuit(
                provider_name=provider_name
            )
        return self._circuits[provider_name]

    def _clean_old_failures(self, circuit: ProviderCircuit) -> None:
        """Remove failure timestamps outside the current window"""
        now = time.time()
        cutoff = now - self.window_seconds
        circuit.failure_timestamps = [
            ts for ts in circuit.failure_timestamps if ts >= cutoff
        ]

    def is_available(self, provider_name: str) -> bool:
        """
        Check if a provider should be attempted.
        
        Returns True if:
          - Circuit is CLOSED (healthy)
          - Circuit is HALF_OPEN (cooldown expired, allow one test)
        
        Returns False if:
          - Circuit is OPEN (recently failed, still in cooldown)
        """
        circuit = self._get_circuit(provider_name)
        now = time.time()

        if circuit.state == CircuitState.CLOSED:
            return True

        if circuit.state == CircuitState.OPEN:
            # Check if cooldown has expired
            time_since_open = now - circuit.opened_at
            if time_since_open >= self.cooldown_seconds:
                # Transition to HALF_OPEN — allow one test request
                circuit.state = CircuitState.HALF_OPEN
                logger.info(
                    f"🔄 Circuit HALF_OPEN for {provider_name} "
                    f"(cooldown {self.cooldown_seconds}s expired)"
                )
                return True
            else:
                remaining = self.cooldown_seconds - time_since_open
                logger.debug(
                    f"⛔ Circuit OPEN for {provider_name} "
                    f"({remaining:.0f}s until retry)"
                )
                return False

        if circuit.state == CircuitState.HALF_OPEN:
            # Already half-open, allow the test request
            return True

        return True  # Default allow

    def record_success(self, provider_name: str) -> None:
        """
        Record a successful provider call.
        Resets the circuit to CLOSED state.
        """
        circuit = self._get_circuit(provider_name)
        circuit.last_success_time = time.time()
        circuit.total_successes += 1
        circuit.consecutive_failures = 0

        if circuit.state != CircuitState.CLOSED:
            old_state = circuit.state
            circuit.state = CircuitState.CLOSED
            circuit.failure_timestamps.clear()
            logger.info(
                f"✅ Circuit CLOSED for {provider_name} "
                f"(recovered from {old_state.value})"
            )

    def record_failure(self, provider_name: str, error_type: str = "unknown") -> None:
        """
        Record a provider failure.
        If failures exceed threshold within window, trip the circuit to OPEN.
        """
        circuit = self._get_circuit(provider_name)
        now = time.time()

        circuit.last_failure_time = now
        circuit.total_failures += 1
        circuit.consecutive_failures += 1
        circuit.failure_timestamps.append(now)

        # Clean old failures outside window
        self._clean_old_failures(circuit)

        recent_failures = len(circuit.failure_timestamps)

        logger.warning(
            f"⚠️ Failure recorded for {provider_name} "
            f"(type={error_type}, "
            f"recent={recent_failures}/{self.failure_threshold}, "
            f"consecutive={circuit.consecutive_failures})"
        )

        # Check if we should trip the circuit
        if circuit.state == CircuitState.HALF_OPEN:
            # Test request failed — go back to OPEN
            circuit.state = CircuitState.OPEN
            circuit.opened_at = now
            logger.warning(
                f"🔴 Circuit re-OPENED for {provider_name} "
                f"(half-open test failed)"
            )

        elif recent_failures >= self.failure_threshold:
            # Too many recent failures — trip the circuit
            circuit.state = CircuitState.OPEN
            circuit.opened_at = now
            logger.warning(
                f"🔴 Circuit OPENED for {provider_name} "
                f"({recent_failures} failures in {self.window_seconds}s window)"
            )

    def get_all_status(self) -> Dict[str, dict]:
        """
        Get health status for all tracked providers.
        Used by /api/health endpoint.
        """
        now = time.time()
        status = {}

        for name, circuit in self._circuits.items():
            time_in_state = None
            if circuit.state == CircuitState.OPEN:
                time_in_state = now - circuit.opened_at

            status[name] = {
                "state": circuit.state.value,
                "consecutive_failures": circuit.consecutive_failures,
                "total_failures": circuit.total_failures,
                "total_successes": circuit.total_successes,
                "last_failure_time": (
                    circuit.last_failure_time if circuit.last_failure_time else None
                ),
                "last_success_time": (
                    circuit.last_success_time if circuit.last_success_time else None
                ),
                "time_in_current_state_seconds": (
                    round(time_in_state, 1) if time_in_state else None
                ),
            }

        return status

    def get_provider_status(self, provider_name: str) -> dict:
        """Get health status for a single provider"""
        if provider_name in self._circuits:
            all_status = self.get_all_status()
            return all_status.get(provider_name, {})
        return {"state": "unknown", "message": "No data recorded yet"}


# Singleton instance
_health_tracker: Optional[ProviderHealthTracker] = None


def get_health_tracker(
    failure_threshold: int = 3,
    window_seconds: int = 300,
    cooldown_seconds: int = 120,
) -> ProviderHealthTracker:
    """Get or create the global health tracker singleton"""
    global _health_tracker
    if _health_tracker is None:
        _health_tracker = ProviderHealthTracker(
            failure_threshold=failure_threshold,
            window_seconds=window_seconds,
            cooldown_seconds=cooldown_seconds,
        )
        logger.info(
            f"🏥 Provider Health Tracker initialized "
            f"(threshold={failure_threshold}, "
            f"window={window_seconds}s, "
            f"cooldown={cooldown_seconds}s)"
        )
    return _health_tracker
