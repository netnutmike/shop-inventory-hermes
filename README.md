# InvenTree + Hermes Integration

Automated shop inventory management combining **InvenTree** (open-source inventory database) with **Hermes Agent** automation for nightly purchase order creation, decision queues, label generation, and more.

**Foundation:** [netnutmike/shop-inventory](https://github.com/netnutmike/shop-inventory) (fork of [scottdube/shop-inventory](https://github.com/scottdube/shop-inventory))

## What This Does

Builds on Scott's proven InvenTree system and automates it with Hermes:

- 🤖 **Nightly LLM Agent**: Mines purchase order emails → creates POs → backfills keywords
- 📋 **Decision Queues**: Parts to merge, overdue orders, inventory decisions → Telegram notifications
- 🏷️ **Label & Barcode Automation**: QR codes, Avery-exact SVG generation, barcode registration
- 📸 **Photo-Based Estimates**: binscan integration for bin fullness detection
- 🔔 **Notifications**: Telegram alerts for stock levels, PO changes, decisions pending
- 📊 **Multi-Site Support**: Automated stock transfers, packing lists, site-to-site sync

## Quick Start

See [GETTING_STARTED.md](./GETTING_STARTED.md) for step-by-step setup.

## Repository Structure

```
shop-inventory-hermes/
├── README.md                           # This file
├── GETTING_STARTED.md                  # Setup walkthrough
├── CONTRIBUTING.md                     # How to contribute
├── TROUBLESHOOTING.md                  # Common issues
├── hermes-agents/
│   └── stockkeeper.md                  # Agent definition
├── hermes-skills/inventory-automation/
│   ├── SKILL.md                        # Skill documentation
│   ├── scripts/
│   ├── templates/
│   └── references/
├── examples/
│   ├── shop_config_template.yml
│   ├── single_site_shop/
│   ├── two_site_shop/
│   └── club_shared_inventory/
└── deployment/
```

## For Other Users

If you want to set up the same system for your shop, fork this repo and follow [GETTING_STARTED.md](./GETTING_STARTED.md).

## Contributing

See [CONTRIBUTING.md](./CONTRIBUTING.md).

## References

- **InvenTree Docs**: https://inventree.org/docs/
- **Hermes Agent**: https://hermes-agent.nousresearch.com/
- **Scott's Original**: https://github.com/scottdube/shop-inventory

---

**New to InvenTree?** Start with [netnutmike/shop-inventory](https://github.com/netnutmike/shop-inventory).
