# keyword_model.py
# Author: Ananya Krishnan


class KeywordModel:
    """A stand-in model that decides with keyword rules. It needs no AI."""

    def decide(self, instructions, history, tools):
        """Return a reply or a tool request, based on the last message."""
        last = history[-1]
        if last["role"] == "tool":
            return {"text": last["content"]}
        text = last["content"].lower()
        if "right for" in text or "good for" in text or "suit" in text or "fit" in text:
            return {
                "tool": "check_product",
                "arguments": {
                    "product_id": last["content"],
                    "customer_id": last["content"],
                },
            }
        if "stock" in text:
            return {"tool": "check_stock", "arguments": {"product_id": last["content"]}}
        if "order" in text or "customer" in text or "hair" in text:
            return {
                "tool": "look_up_customer",
                "arguments": {"customer_id": last["content"]},
            }
        if "hello" in text:
            return {"text": "Hello! How can I help you today?"}
        return {
            "text": "I'm not sure how to help with that. I can check an order, "
            "stock, or whether a product fits your hair type."
        }
