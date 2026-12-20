from decimal import Decimal

SAMPLE_CSV = """sku,name,category,unit,price
HW-001,Soft close hinge 35mm,Hinges,pcs,85
HW-004,Telescopic channel 18 inch,Drawer channels,pair,210
HW-010,Sliding door roller set,Fittings,set,520
"""


def import_catalog(client, csv_text=SAMPLE_CSV):
    return client.post(
        "/products/import",
        files={"file": ("products.csv", csv_text.encode("utf-8"), "text/csv")},
    )


def test_health(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_import_creates_then_updates(client):
    first = import_catalog(client).json()
    assert first == {"created": 3, "updated": 0, "errors": []}

    second = import_catalog(client).json()
    assert second == {"created": 0, "updated": 3, "errors": []}


def test_import_rejects_missing_columns(client):
    response = import_catalog(client, "a,b\n1,2\n")
    assert response.status_code == 400


def test_list_products_sorted_by_sku(client):
    import_catalog(client)
    products = client.get("/products").json()
    assert len(products) == 3
    assert products[0]["sku"] == "HW-001"


def test_empty_boq_is_rejected(client):
    response = client.post("/quotes", json={"raw_boq": "   \n  "})
    assert response.status_code == 400
    assert response.json()["detail"] == "BOQ is empty"


def test_quote_needs_a_catalog(client):
    response = client.post("/quotes", json={"raw_boq": "Hinge 5 pcs"})
    assert response.status_code == 400
    assert "No products" in response.json()["detail"]


def test_create_quote_matches_and_totals(client):
    import_catalog(client)
    response = client.post(
        "/quotes",
        json={
            "customer_name": "Test Contractor",
            "raw_boq": "Soft close hinge - 50 pcs\nMagic corner unit 2 pcs",
        },
    )
    assert response.status_code == 200
    data = response.json()

    assert data["status"] == "draft"
    assert len(data["lines"]) == 2

    matched, unmatched = data["lines"]
    assert matched["match_status"] == "matched"
    assert matched["product"]["sku"] == "HW-001"
    assert Decimal(matched["quantity"]) == Decimal("50")
    assert Decimal(matched["line_total"]) == Decimal("4250")

    assert unmatched["match_status"] == "unmatched"
    assert unmatched["product"] is None
    assert unmatched["line_total"] is None

    assert Decimal(data["total"]) == Decimal("4250")


def test_get_quote_and_missing_quote(client):
    import_catalog(client)
    created = client.post("/quotes", json={"raw_boq": "Soft close hinge 10 pcs"}).json()

    fetched = client.get(f"/quotes/{created['id']}")
    assert fetched.status_code == 200
    assert Decimal(fetched.json()["total"]) == Decimal("850")

    assert client.get("/quotes/9999").status_code == 404