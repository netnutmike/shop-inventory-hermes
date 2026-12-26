# TRAPS.md — Expensive Lessons from Scott's Inventory System

Copied from [scottdube/shop-inventory](https://github.com/scottdube/shop-inventory).

This is **not** an exhaustive list of everything that *could* go wrong. It's the edge cases that *did* go wrong during the initial build and are worth learning from.

## Part Management

### Trap: Defaulting `pack_quantity` to 1

**What went wrong:**  
Most supplier parts arrived as 1-unit orders. The temptation: "assume `pack_quantity=1` and default it." Result: 688 of 706 supplier parts ended up with pack=1, including:
- A 3-pack sold and priced at $19.82 *per pack*, recorded as $19.82 *per unit* (and thus 3x overvalued)
- Assortment kits incorrectly treated as single items
- When a later adjustment discovered the error, every downstream script had to know *which parts it applied to* — the 18 that were correct and the 688 that weren't

**Solution:**  
Never default `pack_quantity`. Require it explicitly. If it's truly 1, state it. If you don't know, leave it empty and add a note explaining why.

**In Hermes:**  
```python
if not line_item.get('pack_quantity'):
    # Refuse to create supplier part
    raise ValueError(f"Line item for {asin} requires 'pack_quantity'")
```

---

### Trap: Footprint Assumption

**What went wrong:**  
"This is a 1/4W resistor, so footprint = 1206" is **wrong** 30% of the time. Actual 1/4W resistors come in:
- 1206, 1210, 1218 (axial)
- 0805, 1206 (SMD chip)
- Spiral/coil forms
- And salvage pieces with hand-written markings that may or may not match

A wrong footprint means a PCB design pulls the wrong part, discovers mid-assembly that it doesn't fit, and the correction arrives too late.

**Solution:**  
Never assert an unmeasured footprint. If you can verify it (measure it, check a datasheet, visually confirm), record it. Otherwise leave the field empty. Empty beats plausible.

**In Hermes:**  
When creating a new part from an order:
```python
footprint = extract_footprint_from_datasheet(part_name)
if not verified:
    part.footprint = ""  # Empty, not guessed
    part.notes += "[FOOTPRINT UNKNOWN]"
```

---

### Trap: `pack_quantity` ≠ Stock Count

**What went wrong:**  
An assortment kit bought as a single unit on Amazon is **1 unit** in inventory — but internally it's 30 resistor values. Confusion between:
- *Count*: How many items does InvenTree have? (1 kit = 1 item)
- *Pack*: How many pieces per vendor unit? (N/A for kits; this is the *container*)
- *Value distribution*: 30 different values inside

A script tried to auto-calculate: "30 values in the kit, so stock = 30 × (units purchased)." Nope. The stock count is 1 (the kit). The 30 is a note or a secondary inventory system.

**Solution:**  
Stock counts usable units. Always. If it's a kit with 30 values and you bought 1, your stock is 1.

**In Hermes:**  
```python
# ✓ Correct
part.quantity = 1  # You have 1 kit
part.notes = "[KIT] 30 resistor values, 850 pcs"

# ✗ Wrong
part.quantity = 30  # Confuses count with distribution
```

---

## Locations & Stock Locations

### Trap: Generic Location Names

**What went wrong:**  
A location called "MOSFET drawer" can't be repurposed. After 3 months it becomes a drawer of mixed parts, and the name becomes a lie. Every search now hits the wrong drawer. Worse, a script that trusts the name (say, a bin-fullness estimator) gives readings for the wrong component type.

**Solution:**  
Locations are **addresses**, not contents. Use hierarchical addressing:
- `A1-R2C3` = Site A, Cabinet 1, Row 2, Column 3
- Actual contents go in the Part records (what you're storing there)
- The location description can hold the hand-written legacy label: "MOSFET drawer (old), now mixed passives"

**In Hermes:**  
```python
# ✓ Correct
location.name = "A1-R2C3"
location.description = "Cabinet 1 Row 2 Col 3"
part.default_location = location  # What's stored *here* goes in the part

# ✗ Wrong
location.name = "MOSFET drawer"  # What if you repurpose it?
```

---

### Trap: Assortment Kits as Parts

**What went wrong:**  
An "850 pcs, 30 values" resistor kit bought as a single unit:
- If treated as a **Part**: "Do I have a 4.7k?" becomes unanswerable without unpacking
- If treated as a **Location**: Each value gets its own stock location inside the kit, allowing per-value inventory

Treating it as a part made it unsearchable for the values inside; you had to remember *which kit* and *which drawer in the kit* held the 4.7k.

**Solution:**  
Assortment kits are **StockLocation** objects with 30 child parts. This makes "Do I have a 4.7k?" answerable and each value manageable.

**In Hermes:**  
```python
# Create kit as a location
kit = StockLocation.objects.create(
    name="Resistor assortment",
    location_type="BINS"
)

# Create child parts for each value
for value in ["4.7k", "10k", ...]:
    part = Part.objects.create(name=f"Resistor {value}")
    stock = StockItem.objects.create(
        part=part,
        location=kit,
        quantity=25  # ~25 per value in a 850/30 kit
    )
```

---

## Purchase Orders

### Trap: "Ordered" ≠ "Received"

**What went wrong:**  
An order placed on Amazon Nov 1. Standard shipping 2-week hold. Auto-script creates a PO and marks it received immediately. By Nov 15, InvenTree shows phantom stock (you have 100 resistors that haven't arrived). Then freight clears, box arrives Dec 1, and you've built 2 projects with stock that didn't exist.

**Solution:**  
POs created from email orders sit in **PLACED** state until a human confirms the box physically arrived. Receiving is explicit: a receiving workflow or a QR scan when you unbox it.

**In Hermes:**  
```python
po = PurchaseOrder.objects.create(
    supplier_reference=order_id,
    status=PurchaseOrderStatus.PLACED.value,  # NOT received
    issue_date=order_date,
)

# Later, when the box arrives:
# User scans QR or confirms manually
po.status = PurchaseOrderStatus.COMPLETE.value
```

---

### Trap: SQLite Contention

**What went wrong:**  
Running two scripts against InvenTree's SQLite database simultaneously:
- Script A creates a PO and starts writing lines
- Script B tries to query the PO list
- SQLite locks for the write; Script B waits; timeout; crash

Especially problematic during nightly automation when a background worker and a cron job both touch the DB.

**Solution:**  
Single-threaded access or explicit locking. For a small shop: disable background workers during nightly syncs, or add a file lock.

**In Hermes:**  
```python
import fcntl

lock_file = Path.home() / ".hermes" / ".inventree.lock"
with open(lock_file, 'w') as lock:
    fcntl.flock(lock.fileno(), fcntl.LOCK_EX)  # Wait for exclusive lock
    try:
        # Perform InvenTree operations
        create_purchase_orders(...)
    finally:
        fcntl.flock(lock.fileno(), fcntl.LOCK_UN)
```

---

## Decision Queues

### Trap: Auto-Executing Merges

**What went wrong:**  
"Part A123 (1/4W Resistor 4.7k) and Part B456 (RES-4.7K 1/4W) look identical. Auto-merge B456 → A123."

Result: A project board with footprint-specific requirements pulled from A123 (1206 pitch) but the auto-merge also consolidated B456 (0805 pitch). One populated board works; the next one doesn't — the parts arrived but the design doesn't match.

**Solution:**  
Never auto-execute anything that can't be undone instantly. Merges, category changes, keyword backfills — all go to a decision queue. User approves/declines from Telegram. Only then execute.

**In Hermes:**  
```python
# ✗ Wrong: auto-execute
merge_parts(part_a, part_b)

# ✓ Correct: queue decision
add_to_decision_queue({
    'type': 'merge_parts',
    'source_pk': part_b.pk,
    'dest_pk': part_a.pk,
    'reason': 'name similarity + same value',
    'created_at': datetime.now(),
    'status': 'pending'
})
# Wait for user approval before executing
```

---

## Stock Counts & Estimates

### Trap: Stocktake Date on Estimates

**What went wrong:**  
"I tallied 50 resistors by hand" gets a stocktake date (certain). Later a script estimates a drawer at 48 based on photos and **also adds a stocktake date** (now marked certain). Now both are recorded as verified, but one is a heuristic guess.

Future reconciliation is impossible: you don't know which one to trust.

**Solution:**  
Counts and estimates are different claims. Only a hand tally gets a stocktake date. Heuristic outputs get recorded with `[ESTIMATE]` in the notes and no date.

**In Hermes:**  
```python
# From hand count
stock.quantity = 50
stock.stocktake_date = datetime.today()

# From binscan photo estimate
stock.quantity = 48
stock.notes = "[ESTIMATE] Bin fullness ~95%, 50-unit capacity"
# NO stocktake_date!
```

---

## Keywords & Search

### Trap: Vocabulary Mismatch

**What went wrong:**  
You search for "distance sensor" but the part is named "VL53L4CD ToF sensor". Substring search doesn't find it. Even worse: search for "ToF" doesn't find "Time-of-Flight" and vice versa.

**Solution:**  
Every part gets plain-language `keywords` on creation. A nightly job backfills the backlog. Keywords are human vocabulary, not part numbers.

**In Hermes:**  
```python
part.keywords = "distance, infrared, time-of-flight, rangefinder"

# When searching:
# User types "distance" → finds the part
# User types "ToF" → finds the part
# User types "ranging" → backfill job ensures this word exists too
```

---

## Multi-Site Coordination

### Trap: Unconfirmed Transfers

**What went wrong:**  
A TransferOrder from Site A to Site B shows "in progress" at Site A but Site B never received it. Weeks later, Site A stock drops, Site B still doesn't have the part, and nobody knows where it is.

**Solution:**  
Transfers require explicit confirmation at both ends. TransferOrder stays in ACTIVE state until Site B confirms receipt.

**In Hermes:**  
```python
# Create transfer
transfer = TransferOrder.objects.create(
    source_location=site_a_location,
    destination_location=site_b_location,
    # ...
)

# Site A ships, marks sent
transfer.status = TransferOrderStatus.SHIPPED.value

# Site B confirms receipt
transfer.status = TransferOrderStatus.COMPLETE.value
# (until then, stock is "in transit," not counted at either site)
```

---

## Scaling & Performance

### Trap: Duplicate Part Dedup Too Broad

**What went wrong:**  
Looking for duplicates on `name` substring alone: "10k resistor" matches "10k-ohm resistor," "10k precision," etc. Auto-merging all of these creates a mega-part with conflicting footprints, suppliers, and use cases.

**Solution:**  
Dedup heuristics are weak. Use multiple signals:
1. Exact IPN match (Mouser/Digi-Key part number)
2. Exact name match
3. Supplier ASIN (Amazon)
4. Only then keyword/description fuzzy match

Anything beyond #3 goes to a decision queue.

**In Hermes:**  
```python
def find_duplicates(part_name, supplier_sku):
    """Find potential duplicate parts."""
    # Exact matches only → auto-merge candidate
    q = Q(IPN__iexact=supplier_sku)
    exact = Part.objects.filter(q)
    
    if exact.count() > 1:
        # Only queue for merge if IPN collision
        return exact
    
    # Fuzzy matches → decision queue only
    q = Q(name__icontains=part_name[:20])
    fuzzy = Part.objects.filter(q)
    
    for part in fuzzy:
        add_to_decision_queue({...})
```

---

## Lessons in Reverse Order (What Worked)

1. **Journal every operation.** Crashes don't erase the record.
2. **Idempotency is non-negotiable.** Supplier reference as the primary key prevents duplicate POs.
3. **QR codes on drawers.** Phone camera, any phone, no special hardware. It works.
4. **SVG label generation.** Print-exact coordinates; no guessing at printer margins.
5. **Decision queues everywhere.** When in doubt, ask the human.

---

**When you hit a new trap in Hermes, add it here.**
