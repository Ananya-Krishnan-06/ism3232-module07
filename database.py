# database.py

import sqlite3


def query_all(db_file, sql, values=()):
    """Run a SELECT and return every row as a dictionary."""
    conn = sqlite3.connect(db_file)
    conn.row_factory = sqlite3.Row
    rows = conn.execute(sql, values).fetchall()
    conn.close()
    return [dict(row) for row in rows]


def query_one(db_file, sql, values=()):
    """Run a SELECT and return the first row as a dictionary, or None."""
    rows = query_all(db_file, sql, values)
    if rows == []:
        return None
    return rows[0]


def change(db_file, sql, values=()):
    """Run an INSERT or UPDATE, save it, and return the ID of the last row inserted."""
    conn = sqlite3.connect(db_file)
    cursor = conn.execute(sql, values)
    conn.commit()
    row_id = cursor.lastrowid
    conn.close()
    return row_id


def create_tables(db_file):
    """Create the tables and the sample rows, unless they are already there."""
    with open("schema.sql") as f:
        script = f.read()
    conn = sqlite3.connect(db_file)
    conn.executescript(script)
    conn.commit()
    conn.close()


def reset_database(db_file):
    """Delete all three tables, then build them again from schema.sql."""
    conn = sqlite3.connect(db_file)
    conn.execute("DROP TABLE IF EXISTS change_requests")
    conn.execute("DROP TABLE IF EXISTS products")
    conn.execute("DROP TABLE IF EXISTS customers")
    conn.commit()
    conn.close()
    create_tables(db_file)


def find_customer(db_file, customer_id):
    """Return one customer as a dictionary, or None if there is no customer with this ID."""
    return query_one(
        db_file, "SELECT * FROM customers WHERE customer_id = ?", (customer_id,)
    )


def find_product(db_file, product_id):
    """Return one product as a dictionary, or None if there is no product with this ID."""
    return query_one(
        db_file, "SELECT * FROM products WHERE product_id = ?", (product_id,)
    )


def add_change_request(db_file, customer_id, new_value):
    """File a new address change request for staff to review and return its number."""
    return change(
        db_file,
        "INSERT INTO change_requests (customer_id, new_value) VALUES (?, ?)",
        (customer_id, new_value),
    )


def find_request(db_file, number):
    """Return one change request, or None if there is no request with this number."""
    return query_one(
        db_file, "SELECT * FROM change_requests WHERE number = ?", (number,)
    )


def waiting_requests(db_file):
    """Return the requests still waiting for staff, oldest first."""
    return query_all(
        db_file,
        "SELECT * FROM change_requests WHERE status = 'waiting' ORDER BY number",
    )


def approve_request(db_file, number):
    """Approve one waiting request: change the customer's address and mark it approved."""
    request = find_request(db_file, number)
    if request is None:
        return f"There is no request {number}."
    if request["status"] != "waiting":
        return f"Request {number} is already {request['status']}."
    conn = sqlite3.connect(db_file)
    conn.execute(
        "UPDATE customers SET address = ? WHERE customer_id = ?",
        (request["new_value"], request["customer_id"]),
    )
    conn.execute(
        "UPDATE change_requests SET status = 'approved' WHERE number = ?", (number,)
    )
    conn.commit()
    conn.close()
    return f"Request {number} approved."


def reject_request(db_file, number):
    """Reject one waiting request. The customer does not change."""
    request = find_request(db_file, number)
    if request is None:
        return f"There is no request {number}."
    if request["status"] != "waiting":
        return f"Request {number} is already {request['status']}."
    sql = "UPDATE change_requests SET status = 'rejected' WHERE number = ?"
    change(db_file, sql, (number,))
    return f"Request {number} rejected."


def all_customers(db_file):
    """Return every customer as a dictionary, ordered by customer ID."""
    return query_all(db_file, "SELECT * FROM customers ORDER BY customer_id")


def all_products(db_file):
    """Return every product as a dictionary, ordered by product ID."""
    return query_all(db_file, "SELECT * FROM products ORDER BY product_id")


def status_report(db_file):
    """Return how many customers have each order status."""
    sql = (
        "SELECT order_status, COUNT(*) AS customers FROM customers "
        "GROUP BY order_status ORDER BY order_status"
    )
    return query_all(db_file, sql)


def restock(db_file, product_id, stock):
    """Set how many of one product are in stock."""
    change(
        db_file,
        "UPDATE products SET stock = ? WHERE product_id = ?",
        (stock, product_id),
    )


def product_ids(db_file):
    """Return every product ID, in order, for the restock dropdown."""
    rows = query_all(db_file, "SELECT product_id FROM products ORDER BY product_id")
    return [row["product_id"] for row in rows]
