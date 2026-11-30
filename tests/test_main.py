import pytest
import os
from inventory.db import Database

@pytest.fixture
def db():
    test_db_file = ":memory:"
    database = Database(db_name=test_db_file)
    return database

def test_add_and_get_item(db):
    item_id = db.add_item("SKU100", "Test Gadget", "Electronics", 15, 5, 49.99, "Shelf A")
    assert item_id == 1
    
    item = db.get_item_by_id(item_id)
    assert item is not None
    assert item["sku"] == "SKU100"
    assert item["name"] == "Test Gadget"
    assert item["quantity"] == 15
    assert item["price"] == 49.99

def test_update_item(db):
    item_id = db.add_item("SKU200", "Widget", "Hardware", 10, 2, 5.0, "Bin 1")
    updated = db.update_item(item_id, "SKU200-REV", "Widget Pro", "Hardware", 4, 7.5, "Bin 2")
    assert updated is True
    
    item = db.get_item_by_id(item_id)
    assert item["sku"] == "SKU200-REV"
    assert item["name"] == "Widget Pro"
    assert item["min_threshold"] == 4

def test_adjust_stock_success(db):
    item_id = db.add_item("SKU300", "Hammer", "Tools", 5, 2, 12.0)
    new_qty = db.adjust_stock(item_id, 10, "IN", "Restock")
    assert new_qty == 15
    
    new_qty = db.adjust_stock(item_id, -3, "OUT", "Sale")
    assert new_qty == 12

def test_adjust_stock_insufficient(db):
    item_id = db.add_item("SKU400", "Nails", "Hardware", 2, 5, 1.0)
    with pytest.raises(ValueError, match="Insufficient stock"):
        db.adjust_stock(item_id, -5, "OUT", "Overdraw")

def test_low_stock_alerts(db):
    db.add_item("SKU500", "Normal Item", "Misc", 10, 3, 2.0)
    db.add_item("SKU501", "Low Item", "Misc", 2, 5, 2.0)
    db.add_item("SKU502", "Empty Item", "Misc", 0, 1, 2.0)
    
    low_items = db.get_low_stock_items()
    assert len(low_items) == 2
    skus = [i["sku"] for i in low_items]
    assert "SKU501" in skus
    assert "SKU502" in skus

def test_delete_item(db):
    item_id = db.add_item("SKU600", "Temp Item", "Misc", 1, 1, 1.0)
    deleted = db.delete_item(item_id)
    assert deleted is True
    assert db.get_item_by_id(item_id) is None
