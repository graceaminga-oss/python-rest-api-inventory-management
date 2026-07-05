# Inventory Management System

A Flask-based inventory management API with CRUD operations, OpenFoodFacts integration, and a CLI interface.

## Features

- RESTful Flask API for inventory management
- In-memory simulated storage with mock inventory data
- External product lookup from OpenFoodFacts by barcode or name
- CLI interface for adding, viewing, updating, deleting, and finding products
- Unit tests for API and CLI interactions

## Requirements

- Python 3.8+
- Flask
- requests
- pytest

## Installation

1. Create a virtual environment:

   ```bash
   python -m venv venv
   .\venv\Scripts\activate
   ```

2. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

## Run the API

python app.py


The API runs at `http://127.0.0.1:5000`.

## API Endpoints

- `GET /inventory` - fetch all inventory items
- `GET /inventory/<id>` - fetch a single item by ID
- `POST /inventory` - add a new inventory item
- `PATCH /inventory/<id>` - update fields on an existing item
- `DELETE /inventory/<id>` - remove an item
- `GET /inventory/fetch?barcode=<barcode>&name=<name>` - search OpenFoodFacts

### Example `POST /inventory`

```json
{
  "barcode": "737628064502",
  "product_name": "Chocolate Milk",
  "quantity": "1L",
  "price": 2.49,
  "stock": 15
}
```

## CLI Usage

Start the CLI after the API is running:

python cli.py


Follow the menu to view items, add new products, update prices or stock, delete items, or fetch data from OpenFoodFacts.

## Testing

Run tests with:

pytest


## Notes

- Inventory data is stored in memory and resets when the app restarts.
- The app uses a mock inventory array and supplements new items with OpenFoodFacts data when available.
