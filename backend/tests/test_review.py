from decimal import Decimal

SAMPLE_CSV = """sku,name,category,unit,price
HW-001,Soft close hinge 35mm,Hinges,pcs,85
HW-004,Telescopic channel 18 inch,Drawer channels,pair,210
HW-010,Sliding door roller set,Fittings,set,520
"""


def import_catalog(client):
    return client.post(
        "/products/import",
        files={"file": ("products.csv", SAMPLE_CSV.encode("utf-8"), "text/csv")},
    )


def product_id(client, sku):
    products = client.get("/products").json()
    return next(p["id"] for p in products if p["sku"] == sku)


def make_quote(client):
    import_catalog(client)
    response = client.post(
        "/quotes",
        json={
            "customer_name": "Test Contractor",
            "raw_boq": (
                "Soft close hinge 10 pcs\n"
                "Drawer slide 18 inch 5 pcs\n"
                "Magic corner unit 2 pcs"
            ),
        },
    )
    return response.json()


def test_review_is_blocked_while_lines_are_unresolved(client):
    quote = make_quote(client)
    statuses = [l["match_status"] for l in quote["lines"]]
    assert statuses == ["matched", "needs_review", "unmatched"]

    response = client.post(f"/quotes/{quote['id']}/review")
    assert response.status_code == 400
    assert "Resolve these lines" in response.json()["detail"]


def test_resolve_review_and_export(client):
    quote = make_quote(client)
    qid = quote["id"]
    review_line = quote["lines"][1]["id"]
    unmatched_line = quote["lines"][2]["id"]

    confirmed = client.patch(
        f"/quotes/{qid}/lines/{review_line}", json={"confirm": True}
    ).json()
    assert confirmed["lines"][1]["match_status"] == "confirmed"

    after_delete = client.delete(f"/quotes/{qid}/lines/{unmatched_line}").json()
    assert len(after_delete["lines"]) == 2

    reviewed = client.post(f"/quotes/{qid}/review")
    assert reviewed.status_code == 200
    assert reviewed.json()["status"] == "reviewed"

    exported = client.get(f"/quotes/{qid}/export")
    assert exported.status_code == 200
    assert "Soft close hinge 35mm" in exported.text
    assert "1,900.00" in exported.text
    assert "Magic corner" not in exported.text


def test_export_requires_review(client):
    quote = make_quote(client)
    response = client.get(f"/quotes/{quote['id']}/export")
    assert response.status_code == 400


def test_editing_a_reviewed_quote_makes_it_a_draft_again(client):
    quote = make_quote(client)
    qid = quote["id"]
    client.patch(f"/quotes/{qid}/lines/{quote['lines'][1]['id']}", json={"confirm": True})
    client.delete(f"/quotes/{qid}/lines/{quote['lines'][2]['id']}")
    assert client.post(f"/quotes/{qid}/review").json()["status"] == "reviewed"

    edited = client.patch(
        f"/quotes/{qid}/lines/{quote['lines'][0]['id']}", json={"quantity": 20}
    ).json()
    assert edited["status"] == "draft"
    assert Decimal(edited["lines"][0]["quantity"]) == Decimal("20")

    assert client.get(f"/quotes/{qid}/export").status_code == 400


def test_choosing_a_product_assigns_price_and_confirms(client):
    quote = make_quote(client)
    qid = quote["id"]
    unmatched_line = quote["lines"][2]["id"]
    roller = product_id(client, "HW-010")

    updated = client.patch(
        f"/quotes/{qid}/lines/{unmatched_line}", json={"product_id": roller}
    ).json()
    line = next(l for l in updated["lines"] if l["id"] == unmatched_line)

    assert line["match_status"] == "confirmed"
    assert Decimal(line["unit_price"]) == Decimal("520")
    assert line["product"]["sku"] == "HW-010"


def test_cannot_confirm_a_line_without_a_product(client):
    quote = make_quote(client)
    qid = quote["id"]
    unmatched_line = quote["lines"][2]["id"]

    response = client.patch(
        f"/quotes/{qid}/lines/{unmatched_line}", json={"confirm": True}
    )
    assert response.status_code == 400


def test_unknown_line_returns_404(client):
    quote = make_quote(client)
    response = client.patch(
        f"/quotes/{quote['id']}/lines/9999", json={"quantity": 3}
    )
    assert response.status_code == 404