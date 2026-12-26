# Scripts Implementation Status

## ✅ Completed (Skeleton with Hermes Patterns)

### Core Scripts
- **po_creation.py** (380 lines)
  - Nightly Gmail order mining → PO creation
  - YAML config loading
  - InvenTree API stubs
  - Telegram notifications
  - Decision queue integration
  - Idempotency by supplier_reference
  - Logging to ~/.hermes/logs/
  - **TODO**: Gmail API implementation, actual InvenTree API calls

- **test_connection.py** (200 lines)
  - Verifies InvenTree connection
  - Checks Gmail credentials
  - Tests Telegram bot token & chat ID
  - Sends test Telegram message
  - Ready to use as-is

- **decision_queue.py** (220 lines)
  - Loads pending decisions from JSONL
  - Processes approve/decline actions
  - Three decision types: merge_parts, override_category, split_order_line
  - Logs to ~/.hermes/logs/
  - **TODO**: Actual InvenTree API calls for merge/update

### References
- **TRAPS.md** (370 lines)
  - Scott's expensive lessons from real usage
  - 12 specific traps with solutions
  - Hermes code examples for each
  - Ready to extend as new lessons emerge

## 🔄 In Progress (Need Real API Integration)

### Gmail API Integration
Needed in `po_creation.py`:
```python
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.oauthlib import flow
from googleapiclient.discovery import build

def setup_gmail(creds_path):
    """Initialize Gmail API with OAuth."""
    # Build service
    # Search emails with query
    # Extract order details from each email
    # Return list of orders
```

**Setup steps:**
1. User goes to Google Cloud Console
2. Creates project, enables Gmail API
3. Creates OAuth 2.0 credentials (Desktop)
4. Downloads JSON → `~/.config/gmail-credentials.json`
5. Script prompts for auth on first run

### InvenTree API Integration
Needed in `po_creation.py` and `decision_queue.py`:
```python
import requests

def create_purchase_order(config, vendor, items):
    """Create a PO in InvenTree via REST API."""
    headers = {
        "Authorization": f"Token {config['inventree']['api_token']}"
    }
    
    # POST /api/order/po/
    response = requests.post(
        f"{config['inventree']['host']}/api/order/po/",
        json={
            "supplier_id": vendor_id,
            "reference": reference,
            "status": PurchaseOrderStatus.PLACED,
            "issue_date": today,
        },
        headers=headers
    )
```

**Reference:**
- InvenTree API docs: http://your-inventree.local/api/
- Key endpoints:
  - `GET /api/company/` → list suppliers
  - `POST /api/order/po/` → create PO
  - `POST /api/order/po/{id}/line/` → add line items
  - `GET /api/part/` → search parts

## 📋 Recommended Next Steps

### Phase 1: Get tests passing (this week)
1. Set up Gmail OAuth locally
2. Implement `mine_gmail_orders()` → stub returns demo orders
3. Run `test_connection.py` ✓ for all three services
4. Run `po_creation.py --dry-run` ✓ shows what would happen

### Phase 2: Connect to InvenTree (next week)
1. Implement actual InvenTree REST API calls
2. Test on a few demo orders
3. Verify idempotency (run twice, same result)
4. Add error handling for network timeouts, invalid tokens

### Phase 3: Decision queue (week after)
1. Implement part merge in InvenTree
2. Test approve/decline flow on Telegram
3. Add "Show pending" Telegram command

### Phase 4: Deploy & monitor (ongoing)
1. Set up cron job: `hermes cron create ...`
2. Monitor logs: `tail -f ~/.hermes/logs/stockkeeper-*.log`
3. Add metrics: N POs created, decision backlog size
4. Document any new traps in TRAPS.md

## 📦 Dependencies

### Required (pick one per platform)
- Python 3.9+
- pyyaml (config loading)
- requests (HTTP to InvenTree/Telegram)
- google-auth-oauthlib (Gmail OAuth)
- google-api-python-client (Gmail API)
- python-telegram-bot (Telegram notifications, optional)

### Optional
- django + inventree (if running scripts on the same machine as InvenTree)

### Installation
```bash
pip install pyyaml requests google-auth-oauthlib google-api-python-client python-telegram-bot
```

## 🧪 Testing Strategy

### Unit Tests
- Idempotency: create same order twice, verify one PO
- Decision queue: load/save decisions, mark executed
- Config loading: valid/invalid YAML handled gracefully

### Integration Tests
- E2E with test Gmail account
- Create a demo PO in test InvenTree instance
- Send test Telegram message

### Manual Testing
1. `python test_connection.py --config ~/.hermes/config/shop-inventory.yml`
2. `python po_creation.py --config ... --dry-run`
3. `hermes cron run "Nightly Inventory Sync" --dry-run`

## 🎯 Success Criteria

✅ Script runs without errors (dry-run)
✅ Idempotency: same input → same output
✅ Config loading: custom YAML file is respected
✅ Logging: all actions logged to `~/.hermes/logs/`
✅ Error handling: timeouts, auth failures handled gracefully
✅ Decision queue: decisions reach Telegram, user can approve/decline
✅ Nightly cron: runs at 2 AM, completes in <5 minutes

## 📝 Documentation

Each script has:
- Docstring explaining purpose
- Usage section with examples
- Configuration section
- Principles (from Scott's design)
- TODO comments for missing implementations

**Generate documentation:**
```bash
pydoc po_creation
pydoc test_connection
pydoc decision_queue
```

---

**Last updated:** 2026-12-26  
**Maintainer:** @netnutmike (and community contributions welcome!)
