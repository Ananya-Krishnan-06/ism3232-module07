import database


def make_db(tmp_path):
    """Create a fresh database with the sample rows, in a folder only this test uses."""
    db_file = tmp_path / "test.db"
    database.create_tables(db_file)
    return db_file


def count_rows(db_file, table):
    """Return how many rows a table has."""
    return database.query_one(db_file, f"SELECT COUNT(*) AS n FROM {table}")["n"]


def test_find_customer_returns_a_dictionary(tmp_path):
    """Looking up a customer by ID returns that customer's row as a dictionary."""
    db_file = make_db(tmp_path)
    customer = database.find_customer(db_file, "C100")
    assert customer["customer_name"] == "Eliza Perez"
    assert customer["hair_type"] == "3B curly"
    assert customer["address"] == "12 Circe Road"


def test_create_tables_twice_adds_no_duplicate_rows(tmp_path):
    """Running create_tables a second time leaves every table's row count the same."""
    db_file = make_db(tmp_path)
    tables = ["customers", "products", "change_requests"]
    before = {t: count_rows(db_file, t) for t in tables}
    database.create_tables(db_file)
    after = {t: count_rows(db_file, t) for t in tables}
    assert before == after
    assert before["customers"] >= 5
    assert before["products"] >= 5
    assert before["change_requests"] == 0


def test_find_customer_needs_the_exact_id(tmp_path):
    """A lookup only matches the exact ID: wrong case, partial IDs, and spaces find nothing."""
    db_file = make_db(tmp_path)
    assert database.find_customer(db_file, "C100") is not None
    assert database.find_customer(db_file, "c100") is None
    assert database.find_customer(db_file, "C10") is None
    assert database.find_customer(db_file, " C100") is None
    assert database.find_product(db_file, "P2") is None


def test_sql_in_a_customer_id_is_just_text(tmp_path):
    """SQL typed into an ID is treated as plain text, so it finds nothing and harms nothing."""
    db_file = make_db(tmp_path)
    assert database.find_customer(db_file, "C100' OR '1'='1") is None
    assert database.find_customer(db_file, "C100'; DROP TABLE customers; --") is None
    assert count_rows(db_file, "customers") >= 5


def test_change_requests_get_numbers_and_wait(tmp_path):
    """Filed requests get numbers 1 and 2, start as waiting, and do not change the address yet."""
    db_file = make_db(tmp_path)
    first = database.add_change_request(db_file, "C100", "9 Pine Street")
    second = database.add_change_request(db_file, "C101", "5 Elm Street")
    assert (first, second) == (1, 2)
    waiting = database.waiting_requests(db_file)
    assert [r["number"] for r in waiting] == [1, 2]
    assert all(r["status"] == "waiting" for r in waiting)
    assert database.find_customer(db_file, "C100")["address"] == "12 Circe Road"


def test_approve_changes_the_address_once(tmp_path):
    """Approving a request updates the address one time, and a second approval does nothing."""
    db_file = make_db(tmp_path)
    database.add_change_request(db_file, "C100", "9 Pine Street")
    assert database.approve_request(db_file, 1) == "Request 1 approved."
    assert database.find_customer(db_file, "C100")["address"] == "9 Pine Street"
    assert database.approve_request(db_file, 1) == "Request 1 is already approved."
    assert database.waiting_requests(db_file) == []


def test_reject_changes_nothing_and_cannot_be_approved_later(tmp_path):
    """Rejecting a request leaves the address alone, and the request cannot be approved afterward."""
    db_file = make_db(tmp_path)
    database.add_change_request(db_file, "C100", "9 Pine Street")
    assert database.reject_request(db_file, 1) == "Request 1 rejected."
    assert database.find_customer(db_file, "C100")["address"] == "12 Circe Road"
    assert database.approve_request(db_file, 1) == "Request 1 is already rejected."
    assert database.find_customer(db_file, "C100")["address"] == "12 Circe Road"
    assert database.find_request(db_file, 1)["status"] == "rejected"


def test_status_report_counts_customers(tmp_path):
    """The report counts how many customers have each order status."""
    db_file = make_db(tmp_path)
    report = database.status_report(db_file)
    assert report == [
        {"order_status": "delivered", "customers": 2},
        {"order_status": "processing", "customers": 2},
        {"order_status": "shipped", "customers": 2},
    ]


def test_restock(tmp_path):
    """Restocking sets the stock of the chosen product."""
    db_file = make_db(tmp_path)
    database.restock(db_file, "P203", 30)
    assert database.find_product(db_file, "P203")["stock"] == 30


def test_restock_leaves_other_products_alone(tmp_path):
    """Restocking one product does not change any other product's stock."""
    db_file = make_db(tmp_path)
    database.restock(db_file, "P203", 30)
    assert database.find_product(db_file, "P200")["stock"] == 15
    assert database.find_product(db_file, "P201")["stock"] == 8
