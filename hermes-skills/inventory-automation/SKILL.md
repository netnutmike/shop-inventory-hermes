---
name: inventory-automation
title: Inventory Automation with InvenTree & Hermes
description: Nightly purchase order creation, decision queues, label generation, and stock management for shop inventory
tags: 
  - inventree
  - automation
  - inventory
  - hermes
---

# Inventory Automation Skill

Automates shop inventory management using InvenTree + Hermes Agent.

## Overview

This skill provides:
- **Nightly PO Creation** — Mines order emails, creates purchase orders
- **Decision Queues** — Part merges, overdue orders, discrepancies via Telegram
- **Label Generation** — QR codes for drawers/locations
- **Stock Filing** — Automated receiving and location assignment
- **Multi-Site Support** — Stock transfers between sites

Based on [scottdube/shop-inventory](https://github.com/scottdube/shop-inventory) architecture, optimized for Hermes.

## Usage

### Installation

```bash
cp -r . ~/.hermes/skills/inventory-automation
```

### Configuration

```bash
cp templates/shop_config_template.yml ~/.hermes/config/shop-inventory.yml
nano ~/.hermes/config/shop-inventory.yml
```

### Nightly Automation

```bash
hermes cron create \
  --name "Nightly Inventory Sync" \
  --script ~/.hermes/skills/inventory-automation/scripts/po_creation.py \
  --deliver telegram \
  "0 2 * * *" "Purchase order automation"
```

### Manual Test

```bash
python scripts/po_creation.py \
  --config ~/.hermes/config/shop-inventory.yml \
  --dry-run
```

## Scripts

| Script | Purpose |
|--------|---------|
| `po_creation.py` | Nightly PO mining from Gmail |
| `decision_queue.py` | Process approve/decline actions |
| `label_generation.py` | Generate QR + barcode labels |
| `stock_filing.py` | Bulk stock filing |
| `sync_locations.py` | Sync location barcodes |

## Templates

| Template | Purpose |
|----------|---------|
| `shop_config_template.yml` | Configuration template |
| `po_decision_template.txt` | Decision message format |
| `location_import_template.csv` | Location/barcode import |

## References

- **TRAPS.md** — Scott's expensive lessons & edge cases
- **INVENTREE_API.md** — API quick reference
- **HERMES_INTEGRATION.md** — How Hermes + InvenTree work together

## Key Principles

1. **Journal-first** — Every run leaves a readable record
2. **Idempotent** — Same input → same result
3. **Decision queues** — All judgments go to a queue, never auto-executed
4. **Clear defaults** — Works out-of-the-box for common cases
5. **Traps documented** — Edge cases become lessons

## Common Workflows

### Create a PO from an order
1. Email arrives with order confirmation
2. Nightly job mines email, creates PO
3. Telegram: "Approve new PO-0123?"
4. User approves → PO created

### Merge duplicate parts
1. Import detects similar parts
2. Telegram: "Merge Part A ← Part B?"
3. User approves
4. Stock moved, suppliers consolidated, old part retired

### File received stock
1. Order physically received
2. User: `stock file 10x Part-XYZ`
3. Stockkeeper asks for location (QR or text)
4. Stock location updated

## Troubleshooting

See [../../TROUBLESHOOTING.md](../../TROUBLESHOOTING.md) for common issues.

For InvenTree-specific traps, see **references/TRAPS.md**.

## Contributing

See [../../CONTRIBUTING.md](../../CONTRIBUTING.md).
