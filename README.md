# optym-litellm

OPTYM plugin for [LiteLLM Proxy](https://docs.litellm.ai/) — intelligent LLM routing & cost optimization.

## What it does

Intercepts every LLM request in your LiteLLM Proxy and routes it through OPTYM for automatic cost optimization. OPTYM selects the best model for each request based on quality requirements, cost, and latency.

**Fail-open by design**: if OPTYM is unreachable, requests pass through to LiteLLM as normal.

## Quickstart

```bash
pip install optym-litellm
```

Add to your LiteLLM `config.yaml`:

```yaml
litellm_settings:
  callbacks:
    - optym_litellm.router.optym_router
```

Set your API key:

```bash
export OPTYM_API_KEY="opty_live_your_key_here"
```

Start LiteLLM as usual:

```bash
litellm --config config.yaml
```

Done. All requests now route through OPTYM.

## Configuration

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `OPTYM_API_KEY` | Yes | — | Your OPTYM API key |
| `OPTYM_BASE_URL` | No | `https://api.optym.pro/v1` | OPTYM API endpoint |
| `OPTYM_TIMEOUT` | No | `30` | Request timeout in seconds |

## How it works

```
Your App → LiteLLM Proxy → [OPTYM Plugin] → OPTYM API → Best Provider
                                                ↓
                                          Cost optimized
                                          Quality preserved
```

1. Your app sends a request to LiteLLM Proxy (any OpenAI-compatible format)
2. The OPTYM plugin intercepts via `async_pre_call_hook`
3. Request is forwarded to OPTYM which selects the optimal model
4. Response returns through LiteLLM to your app
5. If OPTYM fails → request goes directly to the configured LiteLLM provider

## Example config

See [`examples/config.yaml`](examples/config.yaml) for a full configuration example.

## License

MIT
