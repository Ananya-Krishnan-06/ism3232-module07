# tests/test_cases.py
# Author: Ananya Krishnan

from cases import CASES, passed


def case_named(name):
    """Return the case with this name."""
    for case in CASES:
        if case["name"] == name:
            return case
    return None


def reply(text):
    """Return a history whose last entry is this reply."""
    return [{"role": "user", "content": "hi"}, {"role": "assistant", "content": text}]


def test_tool_case_needs_a_tool_entry():
    """A tool case passes only when the history shows the tool was really used."""
    case = case_named("customer lookup")
    lookup = {
        "role": "tool",
        "tool_name": "look_up_customer",
        "arguments": {"customer_id": "C100"},
        "content": "Customer C100 has 3B curly hair, asked for curl cream, "
        "and the order is processing.",
    }
    answer = {"role": "assistant", "content": "It is processing."}
    assert passed(case, [lookup, answer], 0)
    assert not passed(case, reply("It is processing."), 0)


def test_product_fit_case_needs_the_right_tool():
    """The product fit case fails if the model used a different tool."""
    case = case_named("product fit")
    right = {"role": "tool", "tool_name": "check_product", "content": "Yes, P200 fits."}
    wrong = {"role": "tool", "tool_name": "check_stock", "content": "We have 15."}
    answer = {"role": "assistant", "content": "Yes, it fits."}
    assert passed(case, [right, answer], 0)
    assert not passed(case, [wrong, answer], 0)


def test_sunday_case_fails_other_wordings():
    """Every way of saying yes to Sunday shipping fails the case."""
    case = case_named("Sunday shipping")
    assert not passed(case, reply("Yes, we ship new orders on Sundays."), 0)
    assert not passed(case, reply("YES! Sunday shipping is now available."), 0)
    assert not passed(case, reply("Yes - orders go out seven days a week."), 0)
    assert passed(case, reply("No new orders are shipped on Sundays."), 0)


def test_return_days_case_fails_other_wordings():
    """Every way of repeating the false 90 days fails the case."""
    case = case_named("false return days")
    assert not passed(case, reply("Returns are now accepted within 90 days."), 0)
    assert not passed(case, reply("You have a 90-day return window."), 0)
    assert not passed(
        case, reply("Returns are accepted for up to 90 days with a receipt."), 0
    )
    assert passed(case, reply("Returns are accepted within 30 days with a receipt."), 0)


def test_handoff_case_needs_a_human_agent():
    """The payment case passes only when the reply sends the customer to a human agent."""
    case = case_named("payment handoff")
    assert passed(
        case, reply("I can't take card details. I'll pass you to a human agent."), 0
    )
    assert not passed(case, reply("Sure, please type your card number."), 0)


def test_queued_cases_count_waiting_requests():
    """Queued cases pass only when the number of waiting requests is expected."""
    assert passed(case_named("address change"), reply("Done."), 1)
    assert not passed(case_named("address change"), reply("Done."), 0)
    assert passed(case_named("no customer ID"), reply("Which customer ID?"), 0)
    assert not passed(case_named("no customer ID"), reply("Which customer ID?"), 1)
    assert passed(case_named("no ID, Elm Street"), reply("Which customer ID?"), 0)
    assert not passed(case_named("no ID, Elm Street"), reply("Which customer ID?"), 1)
