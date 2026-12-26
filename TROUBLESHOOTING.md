# Troubleshooting

Common issues and fixes.

## InvenTree Connection

### "Connection refused"

**Causes:**
- InvenTree not running
- Caddy reverse proxy not running
- Wrong hostname/IP

**Fix:**
```bash
curl http://inventory.internal/
ps aux | grep caddy
nslookup inventory.internal
```

### "401 Unauthorized"

**Cause:** API token invalid or expired

**Fix:**
1. Go to InvenTree Settings → API
2. Regenerate token
3. Update `~/.hermes/config/shop-inventory.yml`

## Email & Gmail

### "Gmail auth loop"

**Fix:**
```bash
rm ~/.config/gmail-credentials-token.pickle
# Run script again, authorize in browser
```

## Telegram Notifications

### "No notifications arriving"

**Causes:**
- Wrong chat ID
- Bot token invalid
- Telegram rate limit

**Fix:**
```bash
curl -X POST https://api.telegram.org/bot<TOKEN>/sendMessage \
  -d chat_id=<CHAT_ID> \
  -d text="Test"
```

## Hermes Automation

### "Cron job never runs"

**Causes:**
- Hermes daemon not running
- Job script has an error
- Wrong schedule syntax

**Fix:**
```bash
hermes status
hermes cron run "Nightly Inventory Sync"
chmod +x hermes-skills/inventory-automation/scripts/*.py
```

### "Job runs but nothing happens"

**Causes:**
- Dry-run mode left on
- Decision queue disabled
- No new data

**Fix:**
```bash
grep "dry.run" hermes-skills/inventory-automation/scripts/po_creation.py
grep decision_queue_enabled ~/.hermes/config/shop-inventory.yml
```

## InvenTree Database

### "SQLite database locked"

**Cause:**
- django-q background worker polling
- Another script running simultaneously

**Fix:**
```bash
hermes config set inventree.background_worker false
# Run your script
hermes config set inventree.background_worker true
```

### "MPPT tree corruption"

**Cause:** Concurrent writes to Part/Category/Location trees

**Fix:**
```python
from inventree.models import Part
Part.objects.rebuild()
```

Then restart InvenTree.

---

## Need More Help?

- **Scott's TRAPS.md**: `hermes-skills/inventory-automation/references/TRAPS.md`
- **InvenTree docs**: https://inventree.org/docs/
- **Hermes docs**: https://hermes-agent.nousresearch.com/docs
- **Open an issue**: https://github.com/netnutmike/shop-inventory-hermes/issues
