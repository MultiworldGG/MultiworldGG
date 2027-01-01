"""AP metadata publication and read-only consumption of DLL checkpoints.

No save/retry selection, timestamp inference, or native journal writes occur in
the client. Receipt accounting and its durable journal belong to the DLL.
"""
from __future__ import annotations

from dataclasses import dataclass

from ..JsonSnapshot import JsonArray, JsonObject, chunked_json_array, freeze_json
from .files import atomic_write_json, load_optional_json_view
from .runtime_snapshots import native_process_pid
from .saved_receipts import SavedReceipts

STATE = "runtime_reconciliation_state.json"
CATALOG = "runtime_receipt_catalog.json"
CATALOG_FIELDS = ("index", "item_id", "location_id", "from_player", "flags",
                  "item_name", "location_name", "from_player_name")


@dataclass(frozen=True)
class _PublishedCatalog:
    receipts: JsonArray
    rows: JsonArray
    binding: tuple


def _catalog_rows(receipts: JsonArray, previous: _PublishedCatalog | None) -> JsonArray:
    # Receipt batches are immutable. An append keeps earlier batches by identity,
    # while resyncs and corrected names replace them, even at the same length.
    if previous is not None and previous.receipts is receipts:
        return previous.rows
    old = previous.receipts.chunks if previous is not None else ()
    old_rows = previous.rows.chunks if previous is not None else ()
    chunks = []
    for index, batch in enumerate(receipts.chunks):
        if index < len(old) and old[index] is batch:
            chunks.append(old_rows[index])
        else:
            # Only network facts belong in the catalog. The DLL resolves grants.
            chunks.append(JsonArray(JsonObject({key: item[key] for key in CATALOG_FIELDS if key in item})
                                    for item in batch))
    return chunked_json_array(tuple(chunks))


def state(session):
    payload = load_optional_json_view(session.bridge_dir / STATE)
    if not isinstance(payload, dict) or payload.get("schema") != "kh3ap.native_reconciliation_state.v1":
        return None
    runtime = session.load_bridge_runtime_status() or {}
    identity = session.slot_data.get("kh3_seed") or {}
    if (payload.get("owner") != "dll" or type(payload.get("process_id")) is not int
            or payload["process_id"] <= 0 or payload["process_id"] != native_process_pid(runtime)
            or payload.get("seed_name") != identity.get("seed_name")
            or type(payload.get("slot")) is not int or payload.get("slot") != identity.get("slot")
            or type(payload.get("delivery_epoch")) is not int):
        return None
    # Invalid membership must fail visibly; never substitute a scalar frontier.
    SavedReceipts.read({"saved_receipts": payload.get("active_receipts")})
    return payload


# The native catalog accepts sparse indices through 1,000,000. AP indices
# grow from zero. Reserve the top of that range by immutable seed row so a
# reconnect, a different check order or a retry never renumbers a receipt.
MAX_RECEIPT_INDEX = 1_000_000


def split_local_junk(session, snapshot):
    """Route verified native completions without reporting local rewards to AP."""
    from ..Items import CONSUMABLE_ITEM_NAMES, item_name_to_id

    seed = session.slot_data["kh3_seed"]
    checked = set(snapshot["checked_locations"])
    local = []
    for offset, row in enumerate(session.slot_data["bridge"]["locations"]):
        name = row.get("local_junk")
        if not name or row["bridge_key"] not in checked:
            continue
        if name not in CONSUMABLE_ITEM_NAMES:
            raise ValueError(f"Invalid local junk reward at {row['bridge_key']}.")
        checked.remove(row["bridge_key"])
        if row.get("bridge_delivery_required"):
            local.append(JsonObject(
                index=MAX_RECEIPT_INDEX - offset, item_id=item_name_to_id[name], item_name=name,
                location_id=row["ap_location_id"], location_name=row["ap_location_name"],
                from_player=seed["slot"], from_player_name=seed["slot_name"], flags=0,
            ))
    session.local_junk_receipts = tuple(local)
    session.local_junk_process_id = snapshot["process_id"]
    return sorted(checked)


def publish_catalog(session):
    native = state(session)
    if native is None:
        return
    items = session._load_ap_items_view()
    status = session.load_ap_status_payload()
    local_slot = native["slot"]
    server_checked = tuple(sorted(status.get("checked_locations", []))) if status.get("connected") else ()
    receipts = items.get("items", JsonArray())
    previous = getattr(session, "_native_receipt_catalog_cache", None)
    local = session.local_junk_receipts if session.local_junk_process_id == native["process_id"] else ()
    binding = (native["process_id"], native["seed_name"], local_slot, server_checked, local)
    if previous is not None and previous.receipts is receipts and previous.binding == binding:
        return
    rows = _catalog_rows(receipts, previous)
    combined = rows
    if local:
        if any(row["index"] >= local[-1]["index"] for row in rows):
            raise ValueError("KH3 AP receipt index overlaps local junk rewards.")
        combined = chunked_json_array((*rows.chunks, JsonArray(local)))
    payload = freeze_json({
        "schema": "kh3ap.receipt_catalog.v4", "process_id": native["process_id"],
        "seed_name": native["seed_name"], "slot": native["slot"], "items": combined,
        "server_checked_locations": list(server_checked),
    })
    # Bridge transport suppresses identical publications, including reconnect.
    atomic_write_json(session.bridge_dir / CATALOG, payload)
    session._native_receipt_catalog_cache = _PublishedCatalog(receipts, rows, binding)
