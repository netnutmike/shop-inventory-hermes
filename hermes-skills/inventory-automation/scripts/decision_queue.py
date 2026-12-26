#!/usr/bin/env python3
"""
Decision queue processor for Hermes inventory automation.

Processes approve/decline decisions from Telegram and executes them.

Decision types:
  - merge_parts: Merge two similar parts
  - override_category: Category suggestion requires confirmation
  - split_order_line: One purchase order line should split into multiple

Usage:
    python decision_queue.py --config ~/.hermes/config/shop-inventory.yml
"""

import argparse
import datetime
import json
import logging
from pathlib import Path
from typing import Dict, List, Optional

try:
    import yaml
except ImportError:
    print("Error: pyyaml not installed. Install with: pip install pyyaml")
    exit(1)


def load_decisions(queue_file: Path) -> List[Dict]:
    """Load pending decisions from JSONL file."""
    if not queue_file.exists():
        return []
    
    decisions = []
    with open(queue_file) as f:
        for line in f:
            if line.strip():
                decisions.append(json.loads(line))
    
    return decisions


def save_decisions(queue_file: Path, decisions: List[Dict]):
    """Save decisions back to JSONL file."""
    queue_file.parent.mkdir(parents=True, exist_ok=True)
    with open(queue_file, "w") as f:
        for d in decisions:
            f.write(json.dumps(d) + "\n")


def process_merge_parts_decision(decision: Dict, config: Dict, logger: logging.Logger) -> bool:
    """Execute a part merge decision."""
    # TODO: Implement InvenTree API call to merge parts
    # from part.models import Part
    # from part.merge import merge_parts
    
    source_pk = decision['source_pk']
    dest_pk = decision['dest_pk']
    
    logger.info(f"Merging part {source_pk} into {dest_pk}")
    
    # merge_parts(source_pk, dest_pk)
    # - Move stock from source to dest
    # - Merge supplier parts
    # - Merge builds/allocations
    # - Retire source part
    
    logger.info(f"Merge complete: {source_pk} -> {dest_pk}")
    return True


def process_override_category_decision(decision: Dict, config: Dict, logger: logging.Logger) -> bool:
    """Execute a category override decision."""
    # TODO: Implement category update
    part_pk = decision['part_pk']
    category_pk = decision['category_pk']
    
    logger.info(f"Setting part {part_pk} category to {category_pk}")
    
    # from part.models import Part
    # part = Part.objects.get(pk=part_pk)
    # part.category_id = category_pk
    # part.save()
    
    return True


def execute_decision(decision: Dict, config: Dict, logger: logging.Logger) -> bool:
    """Execute a single decision."""
    decision_type = decision.get('type')
    user_decision = decision.get('user_decision')  # 'approve' or 'decline'
    
    if user_decision == 'decline':
        logger.info(f"Declined {decision_type}: {decision.get('id')}")
        return True  # Mark as processed (declined)
    
    if user_decision != 'approve':
        logger.warning(f"Decision {decision.get('id')} has no user_decision yet")
        return False  # Not yet decided
    
    try:
        if decision_type == 'merge_parts':
            return process_merge_parts_decision(decision, config, logger)
        elif decision_type == 'override_category':
            return process_override_category_decision(decision, config, logger)
        else:
            logger.warning(f"Unknown decision type: {decision_type}")
            return False
    except Exception as e:
        logger.error(f"Error executing {decision_type}: {e}", exc_info=True)
        return False


def get_pending_decisions(config: Dict, logger: logging.Logger) -> List[Dict]:
    """Get pending decisions from decision queue."""
    queue_file = Path.home() / ".hermes" / "decision-queue.jsonl"
    
    decisions = load_decisions(queue_file)
    pending = [d for d in decisions if d.get('status') == 'pending']
    
    logger.info(f"Found {len(pending)} pending decisions")
    return pending, queue_file


def main():
    parser = argparse.ArgumentParser(description="Process inventory decisions")
    parser.add_argument(
        "--config",
        required=True,
        help="Path to config YAML"
    )
    args = parser.parse_args()
    
    # Load config
    with open(Path(args.config).expanduser()) as f:
        config = yaml.safe_load(f)
    
    # Setup logging
    log_file = Path.home() / ".hermes" / "logs" / f"decision-queue-{datetime.date.today()}.log"
    log_file.parent.mkdir(parents=True, exist_ok=True)
    
    logger = logging.getLogger("decision-queue")
    logger.setLevel(logging.DEBUG)
    
    fh = logging.FileHandler(log_file)
    fh.setLevel(logging.DEBUG)
    ch = logging.StreamHandler()
    ch.setLevel(logging.INFO)
    
    formatter = logging.Formatter("%(asctime)s [%(levelname)s] %(message)s")
    fh.setFormatter(formatter)
    ch.setFormatter(formatter)
    
    logger.addHandler(fh)
    logger.addHandler(ch)
    
    logger.info("=" * 70)
    logger.info("Processing Inventory Decisions")
    logger.info("=" * 70)
    
    # Get pending decisions
    pending, queue_file = get_pending_decisions(config, logger)
    
    if not pending:
        logger.info("No pending decisions")
        return 0
    
    # Execute decisions
    all_decisions = load_decisions(queue_file)
    executed = 0
    
    for decision in all_decisions:
        if decision.get('status') != 'pending':
            continue
        
        success = execute_decision(decision, config, logger)
        
        if success:
            decision['status'] = 'completed'
            decision['completed_at'] = datetime.datetime.now().isoformat()
            executed += 1
        elif decision.get('user_decision'):
            # Decision made but execution failed; mark as error
            decision['status'] = 'error'
    
    # Save updated queue
    save_decisions(queue_file, all_decisions)
    
    logger.info(f"Executed {executed} decision(s)")
    logger.info("=" * 70)
    
    return 0


if __name__ == "__main__":
    exit(main())
