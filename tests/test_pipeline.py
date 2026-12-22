import unittest

from src.pipeline import duplicate_ids, validate_rows


class PipelineTests(unittest.TestCase):
    def test_duplicate_ids_are_found(self):
        rows = [
            {"transaction_id": "tx-1"},
            {"transaction_id": "tx-2"},
            {"transaction_id": "tx-1"},
        ]
        self.assertEqual(duplicate_ids(rows), ["tx-1"])

    def test_valid_amount_passes(self):
        rows = [{
            "transaction_id": "tx-1",
            "amount_cents": "1250",
            "currency": "USD",
        }]
        self.assertEqual(
            validate_rows(rows, {"transaction_id", "amount_cents", "currency"}),
            [],
        )

    def test_negative_amount_fails(self):
        rows = [{
            "transaction_id": "tx-1",
            "amount_cents": "-100",
            "currency": "USD",
        }]
        self.assertTrue(
            validate_rows(rows, {"transaction_id", "amount_cents", "currency"})
        )


if __name__ == "__main__":
    unittest.main()
