import builtins
import cli


def test_print_menu(capsys):
    cli.print_menu()

    captured = capsys.readouterr()

    assert "Inventory Management CLI" in captured.out


def test_view_all_inventory(monkeypatch):

    class FakeResponse:
        ok = True

        def json(self):
            return {"inventory": []}

    monkeypatch.setattr(
        cli.requests,
        "get",
        lambda url, timeout=5: FakeResponse()
    )

    cli.view_all_inventory()


def test_view_item_invalid_id(monkeypatch, capsys):

    monkeypatch.setattr(
        builtins,
        "input",
        lambda prompt="": "abc"
    )

    cli.view_item()

    captured = capsys.readouterr()

    assert "Invalid ID" in captured.out


def test_add_item_invalid_price(monkeypatch, capsys):

    inputs = iter([
        "",             # barcode
        "",             # product name
        "",             # quantity
        "not-a-number", # price
        "0"             # stock
    ])

    monkeypatch.setattr(
        builtins,
        "input",
        lambda prompt="": next(inputs)
    )

    cli.add_item()

    captured = capsys.readouterr()

    assert "Invalid price entered." in captured.out


def test_delete_item_invalid_id(monkeypatch, capsys):

    monkeypatch.setattr(
        builtins,
        "input",
        lambda prompt="": "abc"
    )

    cli.delete_item()

    captured = capsys.readouterr()

    assert "Invalid ID" in captured.out


def test_fetch_product_requires_search_term(monkeypatch, capsys):

    inputs = iter([
        "n",   # search by name
        ""     # empty product name
    ])

    monkeypatch.setattr(
        builtins,
        "input",
        lambda prompt="": next(inputs)
    )

    cli.fetch_product()

    captured = capsys.readouterr()

    assert "Search terms are required" in captured.out