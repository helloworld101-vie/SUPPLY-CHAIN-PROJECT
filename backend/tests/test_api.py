"""
API integration tests using httpx AsyncClient with SQLite in-memory DB.
Tests all main endpoints for correctness.
"""
import uuid
import pytest
from decimal import Decimal
from datetime import date

from httpx import AsyncClient


# ─── Suppliers ────────────────────────────────────────────────────────────────

async def test_get_suppliers_empty(client: AsyncClient):
    """GET /suppliers/ returns empty list when DB is empty."""
    resp = await client.get("/api/v1/suppliers/")
    assert resp.status_code == 200
    assert resp.json() == []


async def test_create_supplier(client: AsyncClient):
    """POST /suppliers/ creates a new supplier and returns it."""
    payload = {
        "name": "Nhà Cung Cấp Test",
        "contact_person": "Nguyễn Test",
        "phone": "0901234567",
        "email": "test@supplier.vn",
        "is_active": True,
    }
    resp = await client.post("/api/v1/suppliers/", json=payload)
    assert resp.status_code == 201
    data = resp.json()
    assert data["name"] == "Nhà Cung Cấp Test"
    assert "id" in data
    return data["id"]


async def test_create_and_get_supplier(client: AsyncClient):
    """Create a supplier then retrieve it by ID."""
    payload = {"name": "Supplier ABC", "is_active": True}
    create_resp = await client.post("/api/v1/suppliers/", json=payload)
    assert create_resp.status_code == 201
    supplier_id = create_resp.json()["id"]

    get_resp = await client.get(f"/api/v1/suppliers/{supplier_id}")
    assert get_resp.status_code == 200
    assert get_resp.json()["name"] == "Supplier ABC"


async def test_update_supplier(client: AsyncClient):
    """PUT /suppliers/{id} updates the supplier."""
    create_resp = await client.post("/api/v1/suppliers/", json={"name": "Old Name", "is_active": True})
    supplier_id = create_resp.json()["id"]

    update_resp = await client.put(
        f"/api/v1/suppliers/{supplier_id}",
        json={"name": "New Name", "phone": "0999888777"}
    )
    assert update_resp.status_code == 200
    assert update_resp.json()["name"] == "New Name"
    assert update_resp.json()["phone"] == "0999888777"


async def test_delete_supplier_soft(client: AsyncClient):
    """DELETE /suppliers/{id} sets is_active=False."""
    create_resp = await client.post("/api/v1/suppliers/", json={"name": "To Delete", "is_active": True})
    supplier_id = create_resp.json()["id"]

    del_resp = await client.delete(f"/api/v1/suppliers/{supplier_id}")
    assert del_resp.status_code == 204

    get_resp = await client.get(f"/api/v1/suppliers/{supplier_id}")
    assert get_resp.status_code == 200
    assert get_resp.json()["is_active"] is False


async def test_get_nonexistent_supplier(client: AsyncClient):
    """GET /suppliers/{id} returns 404 for nonexistent id."""
    resp = await client.get(f"/api/v1/suppliers/{uuid.uuid4()}")
    assert resp.status_code == 404


# ─── Categories ──────────────────────────────────────────────────────────────

async def test_get_categories_empty(client: AsyncClient):
    resp = await client.get("/api/v1/categories/")
    assert resp.status_code == 200
    assert resp.json() == []


# ─── Ingredients ─────────────────────────────────────────────────────────────

async def test_get_ingredients_empty(client: AsyncClient):
    resp = await client.get("/api/v1/ingredients/")
    assert resp.status_code == 200
    assert resp.json() == []


async def test_create_ingredient(client: AsyncClient):
    """POST /ingredients/ creates a new ingredient."""
    payload = {
        "sku": "ING-TEST-001",
        "name": "Thịt Bò Test",
        "unit": "kg",
        "unit_cost": "450000",
        "min_stock_level": "20",
        "is_perishable": True,
        "is_active": True,
    }
    resp = await client.post("/api/v1/ingredients/", json=payload)
    assert resp.status_code == 201
    data = resp.json()
    assert data["sku"] == "ING-TEST-001"
    assert data["name"] == "Thịt Bò Test"
    assert "id" in data


async def test_create_duplicate_sku_fails(client: AsyncClient):
    """Creating ingredient with duplicate SKU should return 409."""
    payload = {
        "sku": "ING-DUP-001",
        "name": "Ingredient 1",
        "unit": "kg",
        "unit_cost": "10000",
        "min_stock_level": "5",
    }
    resp1 = await client.post("/api/v1/ingredients/", json=payload)
    assert resp1.status_code == 201

    payload["name"] = "Ingredient 2"
    resp2 = await client.post("/api/v1/ingredients/", json=payload)
    assert resp2.status_code == 409


async def test_update_ingredient(client: AsyncClient):
    """PUT /ingredients/{id} updates ingredient fields."""
    create_resp = await client.post("/api/v1/ingredients/", json={
        "sku": "ING-UPD-001",
        "name": "Old Name",
        "unit": "kg",
        "unit_cost": "10000",
        "min_stock_level": "5",
    })
    ing_id = create_resp.json()["id"]

    update_resp = await client.put(f"/api/v1/ingredients/{ing_id}", json={"name": "New Name", "unit_cost": "20000"})
    assert update_resp.status_code == 200
    assert update_resp.json()["name"] == "New Name"


async def test_search_ingredients(client: AsyncClient):
    """GET /ingredients/?search=... filters by name or SKU."""
    for sku, name in [("SKU-A", "Cà Chua"), ("SKU-B", "Thịt Bò"), ("SKU-C", "Cá Hồi")]:
        await client.post("/api/v1/ingredients/", json={
            "sku": sku,
            "name": name,
            "unit": "kg",
            "unit_cost": "10000",
            "min_stock_level": "5",
        })

    resp = await client.get("/api/v1/ingredients/?search=cà")
    assert resp.status_code == 200
    data = resp.json()
    assert len(data) == 1
    assert data[0]["name"] == "Cà Chua"


# ─── Purchase Orders ──────────────────────────────────────────────────────────

async def test_get_purchase_orders_empty(client: AsyncClient):
    resp = await client.get("/api/v1/purchase-orders/")
    assert resp.status_code == 200
    assert resp.json() == []


async def test_create_purchase_order(client: AsyncClient):
    """POST /purchase-orders/ creates a PO with items."""
    # Create supplier first
    sup = await client.post("/api/v1/suppliers/", json={"name": "Supplier PO", "is_active": True})
    supplier_id = sup.json()["id"]

    # Create ingredient
    ing = await client.post("/api/v1/ingredients/", json={
        "sku": "PO-ING-001",
        "name": "Nguyên liệu PO",
        "unit": "kg",
        "unit_cost": "100000",
        "min_stock_level": "10",
    })
    ing_id = ing.json()["id"]

    payload = {
        "po_number": "PO-TEST-001",
        "supplier_id": supplier_id,
        "items": [
            {
                "ingredient_id": ing_id,
                "quantity_ordered": "50",
                "unit_price": "100000",
            }
        ]
    }
    resp = await client.post("/api/v1/purchase-orders/", json=payload)
    assert resp.status_code == 201
    data = resp.json()
    assert data["po_number"] == "PO-TEST-001"
    assert data["status"] == "draft"
    assert len(data["items"]) == 1
    # Check computed subtotal
    item = data["items"][0]
    assert float(item["subtotal"]) == pytest.approx(float("50") * float("100000"))


async def test_purchase_order_status_update(client: AsyncClient):
    """PATCH /purchase-orders/{id} updates status."""
    sup = await client.post("/api/v1/suppliers/", json={"name": "Supplier S", "is_active": True})
    supplier_id = sup.json()["id"]

    po = await client.post("/api/v1/purchase-orders/", json={
        "po_number": "PO-TEST-002",
        "supplier_id": supplier_id,
        "items": []
    })
    po_id = po.json()["id"]

    update_resp = await client.patch(f"/api/v1/purchase-orders/{po_id}", json={"status": "submitted"})
    assert update_resp.status_code == 200
    assert update_resp.json()["status"] == "submitted"


# ─── Health ───────────────────────────────────────────────────────────────────

async def test_health_check(client: AsyncClient):
    """GET /health returns status ok."""
    resp = await client.get("/health")
    assert resp.status_code == 200
    assert resp.json()["status"] == "ok"


# ─── Dashboard Stats ──────────────────────────────────────────────────────────

async def test_dashboard_stats_empty(client: AsyncClient):
    """GET /dashboard/stats returns zeros when DB is empty."""
    resp = await client.get("/api/v1/dashboard/stats")
    assert resp.status_code == 200
    data = resp.json()
    assert data["total_ingredients"] == 0
    assert data["low_stock_count"] == 0
    assert data["expiring_soon_count"] == 0
    assert data["pending_orders_count"] == 0


