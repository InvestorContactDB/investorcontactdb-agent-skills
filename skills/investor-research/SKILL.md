---
name: investor-research
description: Research published investment firms and people, screen opportunities against documented mandates and cite the evidence from InvestorContactDB.
---

Use the configured InvestorContactDB MCP server. Its remote URL is `https://investorcontactdb.com/api/mcp`. The client sends the account’s API key in the Bearer header.

1. Use `account_usage` when the user asks about access or usage. On 401 or 403, explain the returned access condition. Keep credentials in the client environment.
2. Use `list_taxonomy` when you need canonical sector or investor type values. Choose `search_firms` for organizations and `search_people` for people. Set the location, opportunity and check range from the user’s request where supplied. Amount filters require a check scope. Missing facts cannot establish a strict match.
3. Inspect `get_firm` or `get_person` with the returned UUID. For every claim about an investment mandate, cite the publisher, source URL, date and supported field. Distinguish a source publication date from its fetch date. For investment events, use the documented REST endpoint if available in the client.
4. Keep an identical idempotency key for an identical search retry. Use a fresh key for changed input or the next cursor. Stop when the result set ends or meets the requested limit.
5. Explain an empty result in terms of current directory coverage. A government filing, a source observation or a similar name alone does not establish that someone is currently looking to invest. Contact delivery is unavailable. Never infer a mailbox from a name and domain.

Public coverage: https://investorcontactdb.com/coverage
API contract: https://investorcontactdb.com/api/v1/openapi.json

When MCP is unavailable, the bundled Python client supports read operations. Run `python3 scripts/research.py --help` from this skill directory. For example, `python3 scripts/research.py firms --country US --query climate` returns the response envelope and source fields.
