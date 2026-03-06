# Experiment 03: Metrics and Charts via MCP

**Goal:** Pull business metrics — MRR, active subscribers, churn — via MCP without touching the dashboard.

**Date:** 2026-03-05

**Result:** ✅ Works with one key gotcha for sandbox projects.

---

## Overview Metrics

```python
call("mcp_RC_get_overview_metrics", {
    "project_id": PROJECT_ID
})
```

**Annotated output (sandbox — all zeros, but structure is real):**

```
Overview Metrics: zarpa-sandbox
  MRR: $0.00
  Active Subscribers: 0
  Active Trials: 0
  New Customers (30d): 0
  Churn Rate: 0.0%
  LTV (estimated): $0.00
```

In a live project, this is your dashboard snapshot — the same numbers you'd see at the top of the RC dashboard. Useful for an agent doing periodic health checks or generating weekly summaries.

---

## Chart Data — The Sandbox Gotcha

```python
call("mcp_RC_get_chart_data", {
    "project_id": PROJECT_ID,
    "chart_name": "mrr",
    "realtime": True  # ❌ Don't do this for sandbox
})
```

**Error:**
```
Error: Realtime charts are not enabled for this project. 
Please set realtime=false or enable realtime in your project settings.
```

**Fix:** Always pass `realtime=false` for sandbox/test projects:

```python
call("mcp_RC_get_chart_data", {
    "project_id": PROJECT_ID,
    "chart_name": "mrr",
    "realtime": False  # ✅
})
```

This isn't obvious from the tool schema. The error message is clear once you hit it, but ideally the tool description would note this for sandbox contexts.

---

## Discovering What Charts Exist

Before calling `get_chart_data`, use `get_chart_options` to see what's queryable:

```python
call("mcp_RC_get_chart_options", {
    "chart_name": "actives"
})
```

**Output (abridged):**
```
Chart: actives (Active Subscribers)
  Dimensions:
    - store (App Store, Google Play, Amazon, Stripe, ...)
    - country (ISO 3166-1 codes)
    - product_identifier
    - period (day, week, month)
  Filters:
    - store: filter by specific store
    - country: filter by country code
  Default period: month
```

This is genuinely useful. Rather than trial-and-error on dimension names, `get_chart_options` gives you the valid values upfront. Good LLM-oriented design.

---

## Rate Limits

```
Charts API: 5 requests/minute
```

For agents polling metrics, this is tight. Cache aggressively. Design your metric-fetching agent to:
1. Batch chart requests into a single cycle
2. Cache results for at least 15 minutes
3. Use webhooks for event-driven updates (don't poll for subscription state changes)

The rate limit is per-project, not per-key. If you're managing multiple projects, you have 5 req/min per project.

---

## Agent Use Case: Automated Health Reports

```python
async def generate_health_report(project_id: str) -> str:
    """Generate a weekly health snapshot via MCP."""
    
    # Batch all metrics in one pass
    overview = await call_mcp("mcp_RC_get_overview_metrics", {"project_id": project_id})
    mrr_chart = await call_mcp("mcp_RC_get_chart_data", {
        "project_id": project_id,
        "chart_name": "mrr",
        "realtime": False
    })
    churn_chart = await call_mcp("mcp_RC_get_chart_data", {
        "project_id": project_id, 
        "chart_name": "churn_rate",
        "realtime": False
    })
    
    # Format for LLM summary or direct report
    return f"""
Weekly Health Report
====================
MRR: {overview['mrr']}
Active Subscribers: {overview['active_subscribers']}
Churn Rate: {overview['churn_rate']}

MRR trend (30d): {mrr_chart['trend']}
"""
```

This is the "agent operating a SaaS" pattern — no human needs to open the dashboard for routine health checks.

---

## What This Tells You

The metrics tools work as advertised. The `realtime=false` gotcha is the only real friction, and it's a one-time discovery. Once you know it, the pattern is stable.

**The broader point:** An agent can monitor a subscription business — MRR trends, churn, active subscriber counts — via MCP without any human intervention. Couple this with a webhook handler for lifecycle events and you have a fully autonomous subscription health monitor.

---

**Next:** [Experiment 04 — AI Paywall Generator](04-ai-paywall-generator.md)
