---
name: polymarket-cli
description: Use the Polymarket CLI (`polymarket`) for market discovery, CLOB data queries, wallet/account checks, and controlled trading workflows. Trigger when tasks involve Polymarket commands, token/market lookup, price/order book retrieval, portfolio reads, or order placement/cancellation from terminal/scripts.
---

# Polymarket CLI Skill

Use `polymarket` as the default interface for Polymarket terminal operations.

## Runbook

1. Verify tool availability.
2. Run read-only diagnostics first.
3. Use JSON output for machine parsing.
4. Ask for explicit confirmation before any state-changing action.

## 1) Verify installation

```bash
which polymarket
polymarket --version
polymarket --help
```

If command is missing, stop and report environment issue.

## 2) Read-only first (safe default)

```bash
polymarket markets list --limit 10
polymarket markets search "bitcoin" --limit 5
polymarket events list --limit 10
polymarket clob ok
polymarket clob book <TOKEN_ID>
polymarket clob midpoint <TOKEN_ID>
polymarket data positions <WALLET_ADDRESS>
```

## 3) JSON-first automation pattern

Prefer:

```bash
polymarket -o json markets list --limit 20
```

When scripting:
- Check exit code.
- In JSON mode, treat `{"error":"..."}` as failure payload.
- Avoid table parsing when JSON is available.

## 4) Confirmation gate (state-changing commands)

Require explicit user confirmation immediately before running:
- `polymarket clob create-order`
- `polymarket clob market-order`
- `polymarket clob post-orders`
- `polymarket clob cancel*`
- `polymarket approve set`
- `polymarket ctf split|merge|redeem|redeem-neg-risk`
- `polymarket wallet reset`

Confirmation message must include:
- exact command,
- key parameters (token/side/price/size/amount),
- risk note (real funds / on-chain gas / irreversible effects).

## 5) Wallet handling

Wallet sources (precedence):
1. `--private-key`
2. `POLYMARKET_PRIVATE_KEY`
3. `~/.config/polymarket/config.json`

Never print raw private keys or secret env values.

## 6) Minimal troubleshooting

- `polymarket clob ok` fails: check network reachability.
- Auth failures on account/trade commands: verify wallet/key config and signature type.
- On-chain failures: verify Polygon gas (MATIC) and approvals.
- If output parsing fails, retry with `-o json`.
