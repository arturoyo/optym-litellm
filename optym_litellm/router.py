"""OPTYM plugin for LiteLLM — routes requests through OPTYM for cost optimization."""

from litellm.integrations.custom_logger import CustomLogger
import httpx
import os
import logging

log = logging.getLogger("optym-litellm")


class OptymRouter(CustomLogger):
    """LiteLLM callback that routes requests through OPTYM for intelligent
    LLM routing and cost optimization.

    Set OPTYM_API_KEY to enable. If unset, all requests pass through unchanged.
    """

    def __init__(self):
        self.base_url = os.getenv("OPTYM_BASE_URL", "https://api.optym.pro/v1")
        self.api_key = os.getenv("OPTYM_API_KEY", "")
        self.enabled = bool(self.api_key)
        self.timeout = float(os.getenv("OPTYM_TIMEOUT", "30"))
        self._client = None
        if not self.enabled:
            log.warning("OPTYM_API_KEY not set — plugin disabled, passing through")

    @property
    def client(self) -> httpx.AsyncClient:
        if self._client is None:
            self._client = httpx.AsyncClient(timeout=self.timeout)
        return self._client

    async def async_pre_call_hook(self, user_api_key_dict, cache, data, call_type):
        """Intercept completion calls and route through OPTYM."""
        if not self.enabled or call_type != "completion":
            return data

        try:
            payload = {
                "model": data.get("model", "opty-balanced"),
                "messages": data.get("messages", []),
            }
            if data.get("max_tokens"):
                payload["max_tokens"] = data["max_tokens"]
            if data.get("temperature") is not None:
                payload["temperature"] = data["temperature"]
            if data.get("stream"):
                payload["stream"] = True

            resp = await self.client.post(
                f"{self.base_url}/chat/completions",
                json=payload,
                headers={
                    "Authorization": f"Bearer {self.api_key}",
                    "Content-Type": "application/json",
                },
            )
            resp.raise_for_status()
            result = resp.json()

            content = result["choices"][0]["message"]["content"]
            return content

        except Exception as e:
            log.error(f"OPTYM routing failed, falling back to direct: {e}")
            return data  # Fail-open: let LiteLLM call the provider directly

    async def async_log_success_event(self, kwargs, response_obj, start_time, end_time):
        """Log OPTYM routing metadata after successful calls."""
        optym_meta = kwargs.get("optional_params", {}).get("optym_metadata")
        if optym_meta:
            log.info(
                "OPTYM routing: tier=%s cost=$%.4f savings=%.0f%%",
                optym_meta.get("tier", "unknown"),
                optym_meta.get("cost", 0),
                optym_meta.get("savings_pct", 0),
            )


# Singleton instance for config.yaml registration
optym_router = OptymRouter()
