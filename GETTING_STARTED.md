# Getting Started: InvenTree + Hermes

This guide walks you through setting up automated inventory management step-by-step.

**Time estimate:** 2-3 hours (most is waiting for downloads/setup)

## Prerequisites

- Mac or Linux machine (Windows: WSL2 recommended)
- InvenTree 1.5+ already running (follow [netnutmike/shop-inventory](https://github.com/netnutmike/shop-inventory) first)
- Hermes Agent installed
- Python 3.9+
- Gmail account (optional but recommended for order automation)
- Telegram account (for notifications)

## Step 1: Clone This Repo

```bash
git clone https://github.com/netnutmike/shop-inventory-hermes.git
cd shop-inventory-hermes
```

## Step 2: Install Hermes Skill

```bash
cp -r hermes-skills/inventory-automation ~/.hermes/skills/
```

## Step 3: Create API Credentials

### InvenTree API Token
1. Open InvenTree (`http://inventory.internal`)
2. Settings → API → Generate Token
3. Copy the token

### Gmail (Optional)
1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create project → Enable Gmail API
3. Create OAuth 2.0 credentials (Desktop app)
4. Download credentials JSON → save to `~/.config/gmail-credentials.json`

### Telegram Bot
1. Chat `@BotFather` in Telegram
2. Send `/newbot`
3. Follow prompts, get your token

## Step 4: Configure Your Shop

```bash
cp examples/shop_config_template.yml ~/.hermes/config/shop-inventory.yml
nano ~/.hermes/config/shop-inventory.yml
```

Fill in:
- `INVENTREE_HOST`: Your InvenTree URL
- `INVENTREE_API_TOKEN`: From step 3
- `TELEGRAM_BOT_TOKEN`: From step 3
- `TELEGRAM_CHAT_ID`: Your chat ID

## Step 5: Test Configuration

```bash
python hermes-skills/inventory-automation/scripts/test_connection.py \
  --config ~/.hermes/config/shop-inventory.yml
```

## Step 6: Create Stockkeeper Agent

```bash
hermes agent new \
  --name stockkeeper \
  --description "Inventory automation and PO management" \
  --model anthropic/claude-opus
```

## Step 7: Schedule Nightly Automation

```bash
hermes cron create \
  --name "Nightly Inventory Sync" \
  --script ~/.hermes/skills/inventory-automation/scripts/po_creation.py \
  --deliver telegram \
  "0 2 * * *" "Purchase order automation"
```

## Step 8: Test

```bash
hermes cron run "Nightly Inventory Sync"
```

You should get a Telegram notification.

## Next Steps

1. Read [TRAPS.md](./hermes-skills/inventory-automation/references/TRAPS.md) — Scott's expensive lessons
2. Customize your location codes in InvenTree
3. Add your first parts
4. Watch the full workflow run

## Troubleshooting

See [TROUBLESHOOTING.md](./TROUBLESHOOTING.md) for common issues.

---

**Need help?** Open an issue.
