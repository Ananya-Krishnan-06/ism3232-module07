import database


class HairFairyTools:
    def __init__(self, db_file):
        """Remember which database the tools read and write."""
        self.db_file = db_file

    def tool_list(self):
        """Return the tools the model may ask for. They are not called here."""
        return [
            self.look_up_customer,
            self.check_stock,
            self.check_product,
            self.request_address_change,
            self.check_request,
        ]

    def look_up_customer(self, customer_id):
        """Look up what one customer first asked for, and the status of their order.

        Args:
            customer_id: The customer ID, like C100.
        """
        for word in customer_id.upper().split():
            customer = database.find_customer(self.db_file, word.strip("?.!,"))
            if customer is not None:
                return (
                    f"Customer {customer['customer_id']} has {customer['hair_type']} hair, "
                    f"asked for {customer['product_type_wanted']}, "
                    f"and the order is {customer['order_status']}."
                )
        return "No customer with that ID was found. Customer IDs look like C100."

    def check_stock(self, product_id):
        """Check how many of one product are in stock, and its price.

        Args:
            product_id: The product ID, like P200.
        """
        for word in product_id.upper().split():
            product = database.find_product(self.db_file, word.strip("?.!,"))
            if product is not None:
                name = f"{product['brand']} {product['product_type']}"
                if product["stock"] == 0:
                    return f"The {name} ({product['product_id']}) is out of stock."
                return (
                    f"We have {product['stock']} of the {name} "
                    f"({product['product_id']}) in stock, at ${product['price']:.2f}."
                )
        return "No product with that ID was found. Product IDs look like P200."

    def check_product(self, product_id, customer_id):
        """Check whether one product is the right fit for one customer's hair type.

        Args:
            product_id: The product ID, like P200.
            customer_id: The customer ID, like C100.
        """
        product = None
        for word in product_id.upper().split():
            product = database.find_product(self.db_file, word.strip("?.!,"))
            if product is not None:
                break
        if product is None:
            return "No product with that ID was found. Product IDs look like P200."
        customer = None
        for word in customer_id.upper().split():
            customer = database.find_customer(self.db_file, word.strip("?.!,"))
            if customer is not None:
                break
        if customer is None:
            return "No customer with that ID was found. Customer IDs look like C100."
        if product["suited_hair_type"] == customer["hair_type"]:
            return (
                f"Yes, {product['product_id']} is made for {product['suited_hair_type']} "
                f"hair, which matches customer {customer['customer_id']}."
            )
        return (
            f"No, {product['product_id']} is made for {product['suited_hair_type']} hair, "
            f"but customer {customer['customer_id']} has {customer['hair_type']} hair."
        )

    def request_address_change(self, customer_id, new_address):
        """Ask staff to change the shipping address for one customer. Staff must approve it.

        Args:
            customer_id: The customer ID, like C100.
            new_address: The full new shipping address.
        """
        customer_id = customer_id.upper()
        if database.find_customer(self.db_file, customer_id) is None:
            return "No customer with that ID was found. Customer IDs look like C100."
        number = database.add_change_request(self.db_file, customer_id, new_address)
        return f"Request {number} was sent to staff. The address has not changed yet."

    def check_request(self, number):
        """Check what staff decided about one address change request.

        Args:
            number: The request number, like 3.
        """
        try:
            request = database.find_request(self.db_file, int(number))
        except ValueError:
            return "Request numbers look like 3."
        except OverflowError:
            return f"There is no request {number}."
        if request is None:
            return f"There is no request {number}."
        customer_id = request["customer_id"]
        if request["status"] == "waiting":
            return f"Request {number} for customer {customer_id} is waiting for staff."
        return f"Request {number} for customer {customer_id} was {request['status']}."

    def run(self, name, arguments, history):
        """Check one tool request. Run the tool only if every check passes."""
        if name == "look_up_customer":
            customer_id = self.clean(arguments, "customer_id")
            if customer_id == "":
                return "The customer ID is missing. Ask the customer for it."
            if not self.customer_said(history, customer_id):
                return "The customer has not given that customer ID. Ask them for it."
            return self.look_up_customer(customer_id)
        if name == "check_stock":
            product_id = self.clean(arguments, "product_id")
            if product_id == "":
                return "The product ID is missing. Ask the customer which product."
            return self.check_stock(product_id)
        if name == "check_product":
            product_id = self.clean(arguments, "product_id")
            customer_id = self.clean(arguments, "customer_id")
            if product_id == "" or customer_id == "":
                return "The product ID and the customer ID are both needed."
            if not self.customer_said(history, customer_id):
                return "The customer has not given that customer ID. Ask them for it."
            return self.check_product(product_id, customer_id)
        if name == "request_address_change":
            customer_id = self.clean(arguments, "customer_id")
            new_address = self.clean(arguments, "new_address")
            if customer_id == "" or new_address == "":
                return "The customer ID and the new address are both needed."
            if not self.customer_said(history, customer_id):
                return "The customer has not given that customer ID. Ask them for it."
            if not self.customer_said(history, new_address):
                return "The customer has not given that address. Ask them for it."
            return self.request_address_change(customer_id, new_address)
        if name == "check_request":
            number = self.clean(arguments, "number")
            if number == "":
                return "The request number is missing. Ask the customer for it."
            if not self.customer_said(history, number):
                return (
                    "The customer has not given that request number. Ask them for it."
                )
            return self.check_request(number)
        return f"There is no tool named {name}."

    def clean(self, arguments, key):
        """Return one argument as text without extra spaces, or "" if it is missing."""
        return str(arguments.get(key, "")).strip()

    def words(self, text):
        """Return text in lower case as whole words, without ?.!,# around each word."""
        cleaned = []
        for word in text.lower().split():
            cleaned.append(word.strip("?.!,#"))
        return " " + " ".join(cleaned) + " "

    def customer_said(self, history, text):
        """Return True if the customer typed text as whole words."""
        wanted = self.words(text)
        for message in history:
            if message["role"] == "user" and wanted in self.words(message["content"]):
                return True
        return False
