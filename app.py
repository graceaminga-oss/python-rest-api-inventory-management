import requests
from flask import Flask, jsonify, request, abort

app = Flask(__name__)

# Sample Inventory

inventory = [
    {
        "id": 1,
        "barcode": "000000000001",
        "product_name": "Organic Almond Milk",
        "brands": "Silk",
        "ingredients_text": "Filtered water, almonds, cane sugar",
        "quantity": "1L",
        "price": 3.99,
        "stock": 24,
        "source": "local"
    },
    {
        "id": 2,
        "barcode": "000000000002",
        "product_name": "Whole Grain Bread",
        "brands": "Nature's Harvest",
        "ingredients_text": "Whole wheat flour, water, yeast, salt",
        "quantity": "600g",
        "price": 2.49,
        "stock": 12,
        "source": "local"
    }
]

NEXT_ID = 3

OPENFOODFACTS_PRODUCT_URL = (
    "https://world.openfoodfacts.org/api/v0/product/{barcode}.json"
)

OPENFOODFACTS_SEARCH_URL = (
    "https://world.openfoodfacts.org/cgi/search.pl"
)


# Helper Functions

def query_openfoodfacts(barcode=None, name=None):
    """Fetch product information from OpenFoodFacts."""

    headers = {
        "User-Agent": "InventoryManagementSystem/1.0"
    }

    # Search by barcode
    if barcode:
        try:
            response = requests.get(
                OPENFOODFACTS_PRODUCT_URL.format(barcode=barcode),
                headers=headers,
                timeout=5
            )
            response.raise_for_status()
            data = response.json()

            if data.get("status") == 1:
                return data.get("product")

        except requests.RequestException:
            return None

    # Search by product name
    if name:
        params = {
            "search_terms": name,
            "search_simple": 1,
            "action": "process",
            "json": 1,
            "page_size": 1
        }

        try:
            response = requests.get(
                OPENFOODFACTS_SEARCH_URL,
                params=params,
                headers=headers,
                timeout=5
            )

            response.raise_for_status()
            data = response.json()

            products = data.get("products", [])
            if products:
                return products[0]

        except requests.RequestException:
            return None

    return None


def find_item(item_id):
    """Find an inventory item by ID."""
    return next((item for item in inventory if item["id"] == item_id), None)


def build_inventory_item(data, external_data=None):
    """Build an inventory item using local data and optional external data."""

    item = {
        "id": data["id"],
        "barcode": data.get("barcode", ""),
        "product_name": data.get("product_name", ""),
        "brands": data.get("brands", ""),
        "ingredients_text": data.get("ingredients_text", ""),
        "quantity": data.get("quantity", ""),
        "price": float(data.get("price", 0.0)),
        "stock": int(data.get("stock", 0)),
        "source": "external" if external_data else "local"
    }

    if external_data:
        item["barcode"] = item["barcode"] or external_data.get("code", "")
        item["product_name"] = item["product_name"] or external_data.get("product_name", "")
        item["brands"] = item["brands"] or external_data.get("brands", "")
        item["ingredients_text"] = (
            item["ingredients_text"]
            or external_data.get("ingredients_text", "")
        )
        item["quantity"] = item["quantity"] or external_data.get("quantity", "")

    return item


# Routes

@app.route("/inventory", methods=["GET"])
def get_inventory():
    return jsonify({"inventory": inventory}), 200


@app.route("/inventory/<int:item_id>", methods=["GET"])
def get_inventory_item(item_id):
    item = find_item(item_id)

    if item is None:
        abort(404, description="Item not found")

    return jsonify(item), 200


@app.route("/inventory", methods=["POST"])
def add_inventory_item():
    global NEXT_ID

    data = request.get_json()

    if not data:
        abort(400, description="JSON body is required.")

    barcode = data.get("barcode", "").strip()
    product_name = data.get("product_name", "").strip()

    if not barcode and not product_name:
        abort(400, description="barcode or product_name is required.")

    external_data = query_openfoodfacts(
        barcode=barcode,
        name=product_name
    )

    new_item = build_inventory_item(
        {
            "id": NEXT_ID,
            **data
        },
        external_data
    )

    inventory.append(new_item)
    NEXT_ID += 1

    return jsonify(new_item), 201


@app.route("/inventory/<int:item_id>", methods=["PATCH"])
def update_inventory_item(item_id):
    item = find_item(item_id)

    if item is None:
        abort(404, description="Item not found")

    data = request.get_json()

    if not data:
        abort(400, description="JSON body is required.")

    for key in [
        "barcode",
        "product_name",
        "brands",
        "ingredients_text",
        "quantity"
    ]:
        if key in data:
            item[key] = data[key]

    if "price" in data:
        try:
            item["price"] = float(data["price"])
        except ValueError:
            abort(400, description="Price must be a number.")

    if "stock" in data:
        try:
            item["stock"] = int(data["stock"])
        except ValueError:
            abort(400, description="Stock must be an integer.")

    return jsonify(item), 200


@app.route("/inventory/<int:item_id>", methods=["DELETE"])
def delete_inventory_item(item_id):
    item = find_item(item_id)

    if item is None:
        abort(404, description="Item not found")

    inventory.remove(item)

    return jsonify({
        "message": "Item deleted successfully."
    }), 200


@app.route("/inventory/fetch", methods=["GET"])
def fetch_external_product():
    barcode = request.args.get("barcode")
    name = request.args.get("name")

    if not barcode and not name:
        abort(
            400,
            description="barcode or name query parameter is required."
        )

    product = query_openfoodfacts(barcode=barcode, name=name)

    if product is None:
        abort(
            404,
            description="Product not found in OpenFoodFacts."
        )

    return jsonify(product), 200


# Error Handlers

@app.errorhandler(400)
def bad_request(error):
    return jsonify({"error": error.description}), 400


@app.errorhandler(404)
def not_found(error):
    return jsonify({"error": error.description}), 404


if __name__ == "__main__":
    app.run(debug=True)