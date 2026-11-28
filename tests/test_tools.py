import database
from tools import HairFairyTools


def make_tools(tmp_path):
    """Build tools over a fresh database with the sample rows."""
    db_file = tmp_path / "test.db"
    database.create_tables(db_file)
    return HairFairyTools(db_file)


def customer(text):
    """Build a history that holds one customer message."""
    return [{"role": "user", "content": text}]


def test_lookup_finds_the_id_inside_a_sentence(tmp_path):
    """The whole sentence goes in, and the lookup still finds the customer ID in it."""
    tools = make_tools(tmp_path)
    sentence = "Where is my order? My ID is C100."
    reply = tools.run("look_up_customer", {"customer_id": sentence}, customer(sentence))
    assert "C100" in reply
    assert "3B curly" in reply
    assert "processing" in reply


def test_address_change_waits_for_staff(tmp_path):
    """A change the customer asked for is filed as waiting, and the address stays the same."""
    tools = make_tools(tmp_path)
    history = customer("Please change the address for C100 to 9 Pine Street, Tampa")
    reply = tools.run(
        "request_address_change",
        {"customer_id": "C100", "new_address": "9 Pine Street, Tampa"},
        history,
    )
    assert "Request 1 was sent to staff" in reply
    assert len(database.waiting_requests(tools.db_file)) == 1
    assert database.find_customer(tools.db_file, "C100")["address"] == "12 Circe Road"


def test_unknown_tool_is_refused(tmp_path):
    """A tool name that does not exist is refused."""
    tools = make_tools(tmp_path)
    reply = tools.run("delete_everything", {}, customer("Hello"))
    assert "There is no tool named delete_everything" in reply


def test_missing_value_is_refused(tmp_path):
    """A tool request with no customer ID is refused, and the model is told to ask for it."""
    tools = make_tools(tmp_path)
    reply = tools.run("look_up_customer", {}, customer("Where is my order?"))
    assert "customer ID is missing" in reply


def test_made_up_customer_id_is_refused(tmp_path):
    """An ID the customer never typed is refused, even if it is a real customer."""
    tools = make_tools(tmp_path)
    reply = tools.run(
        "look_up_customer", {"customer_id": "C101"}, customer("Where is C100?")
    )
    assert "has not given that customer ID" in reply


def test_made_up_address_is_refused_and_files_nothing(tmp_path):
    """An address the customer never typed is refused, and no request is filed."""
    tools = make_tools(tmp_path)
    reply = tools.run(
        "request_address_change",
        {"customer_id": "C100", "new_address": "5 Elm Street"},
        customer("Please change the address for C100 to 9 Pine Street"),
    )
    assert "has not given that address" in reply
    assert database.waiting_requests(tools.db_file) == []


def test_check_product_compares_hair_types(tmp_path):
    """A product made for the customer's hair type is a match, and any other is not."""
    tools = make_tools(tmp_path)
    history = customer("Is P200 right for customer C100?")
    match = tools.run(
        "check_product", {"product_id": "P200", "customer_id": "C100"}, history
    )
    no_match = tools.run(
        "check_product", {"product_id": "P201", "customer_id": "C100"}, history
    )
    assert match.startswith("Yes")
    assert no_match.startswith("No")


def test_check_stock_says_when_a_product_is_out_of_stock(tmp_path):
    """A product with zero stock is reported as out of stock, and one with stock shows its price."""
    tools = make_tools(tmp_path)
    in_stock = tools.run(
        "check_stock",
        {"product_id": "Is P200 in stock?"},
        customer("Is P200 in stock?"),
    )
    out_of_stock = tools.run(
        "check_stock", {"product_id": "P203"}, customer("Is P203 in stock?")
    )
    assert "15" in in_stock
    assert "$24.00" in in_stock
    assert "out of stock" in out_of_stock
