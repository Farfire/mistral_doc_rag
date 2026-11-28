import unittest

from app.conversation import build_messages


class ConversationTests(unittest.TestCase):
    def test_each_request_gets_an_independent_history(self):
        first = build_messages([], "first user's message")
        second = build_messages([], "second user's message")

        self.assertEqual([item["content"] for item in first], ["first user's message"])
        self.assertEqual([item["content"] for item in second], ["second user's message"])
        self.assertIsNot(first, second)

    def test_building_a_turn_does_not_mutate_the_callers_history(self):
        history = [{"role": "user", "content": "previous question"}]

        messages = build_messages(history, "current question")

        self.assertEqual(len(history), 1)
        self.assertEqual(len(messages), 2)


if __name__ == "__main__":
    unittest.main()
