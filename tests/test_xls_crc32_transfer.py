"""Regression checks for the narrow affine-IR gate used in the CRC experiment."""
import unittest

from hls_eval_experiments.xls_crc32.verify_widths import affine_ops


class AffineGateTest(unittest.TestCase):
    header = "top fn checksum(message: bits[32] id=1) -> bits[32] {\n"

    def test_affine_mixed_operations(self):
        text = (self.header + "  low: bits[1] = bit_slice(message, start=0, width=1, id=2)\n"
                "  wide: bits[32] = sign_ext(low, new_bit_count=32, id=3)\n"
                "  ret result: bits[32] = xor(message, wide, id=4)\n}")
        self.assertEqual(affine_ops(text, 32), {"bit_slice": 1, "sign_ext": 1, "xor": 1})

    def test_nonlinear_or_unimplemented_nodes_refused(self):
        for op in ("and", "or", "add", "invoke"):
            with self.subTest(op=op), self.assertRaisesRegex(ValueError, "Unsupported"):
                affine_ops(self.header + f"  ret x: bits[32] = {op}(message, message, id=2)\n}}", 32)

    def test_mismatched_input_width_refused(self):
        with self.assertRaisesRegex(ValueError, "signature"):
            affine_ops(self.header + "  ret result: bits[32] = not(message, id=2)\n}", 16)

    def test_partial_function_refused(self):
        for ending in ("}", "  ret result: bits[32] = not(message, id=2)"):
            with self.subTest(ending=ending), self.assertRaises(ValueError):
                affine_ops(self.header + ending, 32)
