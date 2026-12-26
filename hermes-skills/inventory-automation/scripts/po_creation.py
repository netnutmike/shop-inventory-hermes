#!/usr/bin/env python3
"""
Nightly purchase order creation from Gmail order confirmations.

Adapted from Scott Dube's amazon_po_create.py for Hermes automation.

Usage:
    hermes cron create \\
      --name "Nightly Inventory Sync" \\
      --script ~/.hermes/skills/inventory-automation/scripts/po_creation.py \\
      --config ~/.hermes/config/shop-inventory.yml \\
      --deliver telegram \\
      "0 2 * * *" "Purchase order automation"

Configuration:
    See examples/shop_config_template.yml

Workflow:
    1. Load config from YAML
    2. Mine Gmail for order confirmations (last 24h)
    3. For each order:
       - Check if PO already exists (idempotent)
       - Parse order details
       - Create/update PO in InvenTree
       - Add decision items to queue
    4. Send Telegram summary
    5. Write journal entry

Principles (from Scott's design):
    - Journal-first: every run leaves a readable record
    - Idempotent: same input → same result (supplier_reference is key)
    - Decision queues: all judgments queued, never auto-executed
    - Clear defaults: works out-of-the-box for common cases
    - Traps documented: edge cases become lessons
"""

import argparse
import datetime
import json
import logging
import os
import re
import sys
from pathlib import Path
from typing import Dict, List, Optional

try:
    import yaml
except ImportError:
    print("Error: pyyaml not installed. Install with: pip install pyyaml")
    sys.exit(1)


# ============================================================================
# Configuration & Setup
# ============================================================================

def load_config(config_path: str) -> Dict:
    """Load configuration from YAML file."""
    with open(Path(config_path).expanduser()) as f:
        config = yaml.safe_load(f)
    return config


def setup_logging(config: Dict) -> logging.Logger:
    """Set up logging with journal file."""
    log_dir = Path.home() / ".hermes" / "logs"
    log_dir.mkdir(parents=True, exist_ok=True)
    
    log_file = log_dir / f"stockkeeper-{datetime.date.today()}.log"
    
    logger = logging.getLogger("stockkeeper")
    logger.setLevel(logging.DEBUG)
    
    # File handler
    fh = logging.FileHandler(log_file)
    fh.setLevel(logging.DEBUG)
    
    # Console handler
    ch = logging.StreamHandler()
    ch.setLevel(logging.INFO)
    
    # Formatter
    fmt = "%(asctime)s [%(levelname)s] %(message)s"
    formatter = logging.Formatter(fmt)
    fh.setFormatter(formatter)
    ch.setFormatter(formatter)
    
    logger.addHandler(fh)
    logger.addHandler(ch)
    
    return logger


# ============================================================================
# Django Setup (InvenTree)
# ============================================================================

def setup_inventree(inventree_host: str):
    """Initialize Django for InvenTree access."""
    try:
        import django
        from django.conf import settings
        
        if not settings.configured:
            # This is a placeholder. In practice, you'd configure Django to point
            # to your InvenTree instance. For now, we're showing the structure.
            raise ImportError("Django not configured for InvenTree. "
                            "Requires InvenTree on the same machine or SSH tunnel.")
        
        django.setup()
    except ImportError as e:
        raise ImportError(f"Cannot connect to InvenTree at {inventree_host}: {e}")


# ============================================================================
# Gmail Mining (Stub - implement with google-auth-oauthlib)
# ============================================================================

def mine_gmail_orders(config: Dict, logger: logging.Logger) -> List[Dict]:
    """
    Mine Gmail for order confirmations from the last 24 hours.
    
    Returns:
        List of order dicts with keys: order_id, vendor, date, items, total
    
    TODO: Implement using google-auth-oauthlib and gmail API
    For now, this is a stub showing the expected interface.
    """
    logger.info("Mining Gmail for order confirmations...")
    
    email_config = config.get("email", {})
    gmail_creds = email_config.get("gmail_credentials")
    search_query = email_config.get("search_query", "has:attachment")
    lookback_days = email_config.get("lookback_days", 1)
    
    # TODO: Use gmail API to search emails
    # service = build('gmail', 'v1', credentials=creds)
    # results = service.users().messages().list(
    #     userId='me',
    #     q=search_query
    # ).execute()
    
    # For now, return empty (dry-run)
    logger.info(f"Dry-run: would search for: {search_query}")
    logger.info(f"Dry-run: would look back {lookback_days} days")
    
    return []


# ============================================================================
# InvenTree PO Creation (Stub)
# ============================================================================

def create_or_update_po(order: Dict, config: Dict, logger: logging.Logger) -> Dict:
    """
    Create or update a purchase order in InvenTree.
    
    Args:
        order: Order dict from mine_gmail_orders()
        config: Configuration dict
        logger: Logger instance
    
    Returns:
        Result dict: {status: 'created'|'updated'|'skipped', po_id: int, reason: str}
    
    Idempotency:
        - Check if PO with supplier_reference=order_id already exists
        - If exists and has lines, skip (idempotent)
        - If exists and empty, can update
    """
    logger.debug(f"Processing order {order.get('order_id')}")
    
    # TODO: Implement InvenTree API calls
    # from order.models import PurchaseOrder
    # from company.models import Company
    
    # Check idempotency
    # po = PurchaseOrder.objects.filter(supplier_reference=order_id).first()
    # if po and po.lines.exists():
    #     return {'status': 'skipped', 'po_id': po.id, 'reason': 'Already has lines'}
    
    # Create PO (pseudo-code):
    # po = PurchaseOrder.objects.create(
    #     supplier_reference=order['order_id'],
    #     supplier=get_supplier(order['vendor']),
    #     reference=f"PO-{datetime.date.today()}-{order['order_id']}",
    #     status=PurchaseOrderStatus.PLACED.value,
    #     issue_date=order['date'],
    # )
    
    return {
        'status': 'skipped',
        'reason': 'InvenTree not configured (dry-run)'
    }


# ============================================================================
# Decision Queue
# ============================================================================

def add_to_decision_queue(item: Dict, config: Dict, logger: logging.Logger):
    """Add an item to the decision queue (approve/decline)."""
    queue_file = Path.home() / ".hermes" / "decision-queue.jsonl"
    queue_file.parent.mkdir(parents=True, exist_ok=True)
    
    # Append as JSONL
    with open(queue_file, "a") as f:
        f.write(json.dumps(item) + "\n")
    
    logger.debug(f"Added decision: {item.get('type')}")


# ============================================================================
# Telegram Notifications
# ============================================================================

def send_telegram_summary(stats: Dict, config: Dict, logger: logging.Logger):
    """Send summary notification to Telegram."""
    telegram_config = config.get("telegram", {})
    bot_token = telegram_config.get("bot_token")
    chat_id = telegram_config.get("chat_id")
    
    if not (bot_token and chat_id):
        logger.warning("Telegram not configured. Skipping notification.")
        return
    
    # TODO: Use python-telegram-bot or requests to send message
    # import requests
    # url = f"https://api.telegram.org/bot{bot_token}/sendMessage"
    # requests.post(url, json={
    #     'chat_id': chat_id,
    #     'text': message
    # })
    
    message = f"""📋 Inventory Sync Complete

✓ {stats['pos_created']} POs created
✓ {stats['pos_updated']} POs updated
✓ {stats['decisions_pending']} decisions pending
⚠️ {stats['errors']} errors

Time: {datetime.datetime.now().strftime('%H:%M:%S')}"""
    
    logger.info(f"Would send to Telegram: {message}")


# ============================================================================
# Main
# ============================================================================

def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description="Nightly PO creation from Gmail order confirmations"
    )
    parser.add_argument(
        "--config",
        required=True,
        help="Path to config YAML (e.g., ~/.hermes/config/shop-inventory.yml)"
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Run without making changes"
    )
    args = parser.parse_args()
    
    # Load config
    try:
        config = load_config(args.config)
    except FileNotFoundError:
        print(f"Error: Config file not found: {args.config}")
        sys.exit(1)
    except yaml.YAMLError as e:
        print(f"Error: Failed to parse config: {e}")
        sys.exit(1)
    
    # Setup logging
    logger = setup_logging(config)
    logger.info("=" * 70)
    logger.info("Stockkeeper Nightly Inventory Sync")
    logger.info(f"Config: {args.config}")
    logger.info(f"Dry-run: {args.dry_run}")
    logger.info("=" * 70)
    
    try:
        # Setup InvenTree connection
        inventree_host = config.get("inventree", {}).get("host")
        logger.info(f"Connecting to InvenTree at {inventree_host}...")
        # setup_inventree(inventree_host)
        
        # Mine Gmail
        orders = mine_gmail_orders(config, logger)
        logger.info(f"Found {len(orders)} orders to process")
        
        # Process each order
        stats = {
            'pos_created': 0,
            'pos_updated': 0,
            'decisions_pending': 0,
            'errors': 0,
            'skipped': 0,
        }
        
        for order in orders:
            result = create_or_update_po(order, config, logger)
            if result['status'] == 'created':
                stats['pos_created'] += 1
            elif result['status'] == 'updated':
                stats['pos_updated'] += 1
            elif result['status'] == 'skipped':
                stats['skipped'] += 1
        
        # Send summary
        logger.info("Sending summary notification...")
        send_telegram_summary(stats, config, logger)
        
        logger.info("=" * 70)
        logger.info(f"Sync complete: {stats}")
        logger.info("=" * 70)
        
    except Exception as e:
        logger.error(f"Fatal error: {e}", exc_info=True)
        sys.exit(1)


if __name__ == "__main__":
    main()
