import database
from agent import SupportChatbot
from fake_model import FakeModel
from tools import HairFairyTools


class SilentModel:
    """A model that never has an answer. It stands in for Ollama being switched off."""

    def decide(self, instructions, history, tools):
        """Return None, as if the model had nothing to say."""
        return


def make_bot(tmp_path, model):
    """Build a chatbot over a fresh database with the sample rows."""
    db_file = tmp_path / "test.db"
    database.create_tables(db_file)
    return SupportChatbot("Aria", "Be friendly.", HairFairyTools(db_file), model)


def ask_for_tool(name, arguments):
    """Build the decision a model returns when it wants a tool."""
    return {"tool": name, "arguments": arguments}


def test_model_chosen_lookup_answers_from_the_database(tmp_path):
    """When the model asks for a lookup, the answer comes from the database, not the model."""
    model = FakeModel(
        [
            ask_for_tool("look_up_customer", {"customer_id": "C100"}),
            {"text": "Your order is still processing."},
        ]
    )
    bot = make_bot(tmp_path, model)
    bot.respond("Has my order shipped? My ID is C100")
    assert bot.history[1]["content"] == (
        "Customer C100 has 3B curly hair, asked for curl cream, "
        "and the order is processing."
    )


def test_made_up_address_never_reaches_the_database(tmp_path):
    """An address the customer never typed is refused, so no request is filed."""
    model = FakeModel(
        [
            ask_for_tool(
                "request_address_change",
                {"customer_id": "C101", "new_address": "123 Main St"},
            ),
            {"text": "What is the new address?"},
        ]
    )
    bot = make_bot(tmp_path, model)
    bot.respond("Please change the address for customer C101")
    assert database.waiting_requests(bot.tools.db_file) == []
