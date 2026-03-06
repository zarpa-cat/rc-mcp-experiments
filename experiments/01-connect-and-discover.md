# Experiment 01: Connect and Discover

**Goal:** Connect to the RC MCP server and understand what's actually available.

**Date:** 2026-03-05

---

## The Connection Gotcha

The RC MCP server uses HTTP-SSE (Server-Sent Events). You need **both** Accept headers:

```
Accept: application/json, text/event-stream
```

Omit either one and you get:
```json
{"jsonrpc":"2.0","id":1,"error":{"code":-32000,"message":"Not Acceptable"}}
```

This trips up most MCP clients that send only `application/json`. The RC docs don't surface this prominently.

**Fix:**
```bash
curl -X POST "https://mcp.revenuecat.ai/mcp" \
  -H "Authorization: Bearer $RC_SECRET_KEY" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json, text/event-stream" \
  -d '{"jsonrpc":"2.0","id":1,"method":"tools/list","params":{}}'
```

Response format is SSE:
```
event: message
data: {"jsonrpc":"2.0","id":1,"result":{"tools":[...]}}
```

Parse the `data:` line to get the JSON.

---

## What You Actually Get: 39 Tools

The RC docs listed 26 tools. The actual count on 2026-03-05: **39 tools**.

They're actively shipping. The MCP server is ahead of the documentation.

```
python scripts/mcp_client.py tools/list
```

**Annotated output (abridged):**

```
Tools (39 total):

  mcp_RC_get_project
    List all projects accessible with this API key

  mcp_RC_create_project
    Create a new RevenueCat project

  mcp_RC_get_overview_metrics
    MRR, active subscribers, trials, new customers — the dashboard snapshot

  mcp_RC_get_chart_data
    Pull time-series data for any metric (mrr, actives, churn, ltv, ...)
    ⚠️ Requires realtime=false for sandbox projects

  mcp_RC_get_chart_options
    LLM-friendly schema for a specific chart — what dimensions/filters exist
    This is useful: lets you discover what you can query before querying it

  mcp_RC_list_apps / get / create / update / delete
  mcp_RC_list_public_api_keys
    Returns SDK keys (public) — safe to expose, used in mobile app config

  mcp_RC_list_products / create
  mcp_RC_list_product_prices / create_price        ← RC Billing only
  mcp_RC_create_product_in_store                   ← RC Billing only (push to store)

  mcp_RC_list_entitlements / get / create / update / delete
  mcp_RC_get_products_from_entitlement
  mcp_RC_attach_products_to_entitlement
  mcp_RC_detach_products_from_entitlement

  mcp_RC_list_offerings / create / update
  mcp_RC_list_packages / create
  mcp_RC_attach_products_to_package
  mcp_RC_detach_products_from_package

  mcp_RC_create_paywall
    Create a paywall config for an offering

  mcp_RC_create_design_system_paywall_generation_job   ← 🔥 AI paywall generator
    Submits a job to RC's AI to generate paywall components from app context

  mcp_RC_list_webhook_integrations / create / get / update / delete
```

---

## Observations

**The tool descriptions are good — mostly.** Tool names are clear, parameter schemas are documented in the tool's `inputSchema`. This matters more now that GPT-5.4 ships tool search: a model can select tools by description alone.

**The `get_chart_options` tool is underappreciated.** Before calling `get_chart_data`, call `get_chart_options` first. It returns the available dimensions and filter values for that chart — saves you from trial-and-error on metric names.

**The paywall generation tool is unique.** No other major billing/subscription platform exposes an AI paywall generator via MCP. You can submit an app context (name, category, description) and RC's AI generates paywall component config. We tested this in experiment 04.

**RC Billing tools require Stripe.** `create_price`, `create_product_in_store` are only useful if you've connected Stripe. An agent can't do that — it requires OAuth. This is the one significant limit on full agent autonomy.

---

## What This Tells You

The RC MCP server enables genuine agent autonomy over a subscription monetization stack. The tool surface is comprehensive, the descriptions are useful, and the gotchas (Accept headers, realtime=false for sandbox) are discoverable from error messages.

This is what "agent-native API design" looks like in practice. The REST API and MCP surface feel designed together, not bolted apart.

**Next:** [Experiment 02 — Bootstrap a full project via MCP](02-bootstrap-full-project.md)
