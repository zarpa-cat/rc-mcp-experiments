# Experiment 02: Bootstrap a Full Project via MCP

**Goal:** Bootstrap a complete RevenueCat monetization stack — zero dashboard touches.

**Date:** 2026-03-05

**Result:** ✅ Fully achievable. Project → App → Products → Entitlement → Offering → Packages, all via MCP.

---

## The Full Sequence

```python
# Full bootstrap via MCP (pseudo-code — see rc-agent-starter for real implementation)

# 1. Get existing project (or create one)
call("mcp_RC_get_project", {})
# → Returns all projects on the key. Use existing or create new.

# 2. Create app
call("mcp_RC_create_app", {
    "project_id": PROJECT_ID,
    "name": "My App",
    "type": "app_store",
    "app_store": {"bundle_id": "com.example.myapp"}
})
# → Returns app_id. RC auto-creates a Test Store app alongside it.

# 3. Create products
call("mcp_RC_create_product", {
    "project_id": PROJECT_ID,
    "app_id": APP_ID,
    "store_identifier": "com.example.myapp.premium_monthly",
    "type": "subscription"
})
# Repeat for annual, lifetime, etc.

# 4. Create entitlement
call("mcp_RC_create_entitlement", {
    "project_id": PROJECT_ID,
    "lookup_key": "premium",
    "display_name": "Premium"
})

# 5. Attach products to entitlement
call("mcp_RC_attach_products_to_entitlement", {
    "project_id": PROJECT_ID,
    "entitlement_id": ENTITLEMENT_ID,
    "product_ids": [MONTHLY_PRODUCT_ID, ANNUAL_PRODUCT_ID]
})

# 6. Create offering
call("mcp_RC_create_offering", {
    "project_id": PROJECT_ID,
    "lookup_key": "default",
    "display_name": "Default Offering",
    "is_current": True,
    "metadata": {"experiment_id": None}
})

# 7. Create packages and attach products
call("mcp_RC_create_package", {
    "project_id": PROJECT_ID,
    "offering_id": OFFERING_ID,
    "lookup_key": "$rc_monthly",
    "display_name": "Monthly"
})
call("mcp_RC_attach_products_to_package", {
    "project_id": PROJECT_ID,
    "offering_id": OFFERING_ID,
    "package_id": MONTHLY_PACKAGE_ID,
    "product_id": MONTHLY_PRODUCT_ID
})
# Repeat for annual package
```

See [rc-agent-starter](https://github.com/zarpa-cat/rc-agent-starter) for the full idempotent implementation.

---

## Annotated MCP Responses

### `mcp_RC_get_project` response

```
Project: zarpa-sandbox (projaf07dfb5)
  Apps: 2 (zarpa-ios, Test Store - zarpa-ios)
  Status: active
  Created: 2026-03-05
```

MCP returns structured text, not raw JSON. More readable for LLM consumption; less convenient for programmatic parsing. Tradeoff that makes sense for the primary use case.

### `mcp_RC_create_app` — the surprise

When you create an App Store app, RC **automatically creates a companion Test Store app**:

```
Created: zarpa-ios (appe5b8a6e17b)
  Type: app_store
  Bundle: com.zarpa.testapp

Also created: Test Store - zarpa-ios (app_test_...)
  Type: test_store
  (Auto-generated for sandbox testing)
```

This isn't documented prominently. The Test Store app can be used with the RC SDK's sandbox mode for testing purchase flows without App Store Connect involvement.

### `mcp_RC_attach_products_to_entitlement` — naming matters

The tool name says "products" (plural), and the parameter is `product_ids` (array). This is consistent with the REST API, but different from what you might expect from "attach product to entitlement" phrasing.

```json
// ✅ Correct
{"product_ids": ["prod_abc", "prod_def"]}

// ❌ Wrong
{"product_id": "prod_abc"}
```

---

## What This Tells You

The MCP bootstrap flow maps cleanly to the REST API — it's the same operations, same order, same IDs. If you've used the REST API, MCP feels familiar. If you haven't, the MCP tool descriptions are a reasonable starting point but you'll still need the conceptual docs to understand the entity relationships (project → app → product → entitlement → offering → package).

**Full agent autonomy over the core setup is real.** An agent can take an idea ("build me a subscription app setup with monthly and annual options") and produce a complete, working RC configuration in one session.

**The gap:** Paywall design still required dashboard interaction before the AI paywall generator tool landed. Now? [See experiment 04](04-ai-paywall-generator.md).

---

**Next:** [Experiment 03 — Metrics and Charts via MCP](03-metrics-and-charts.md)
