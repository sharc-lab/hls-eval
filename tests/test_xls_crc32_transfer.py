"""Regression checks for the narrow affine-IR gate used in the CRC experiment."""
import unittest
import tempfile
from pathlib import Path

from hls_eval_experiments.xls_crc32.verify_widths import affine_ops
from hls_eval_experiments.xls_crc32.raw_affine import symbolic


class AffineGateTest(unittest.TestCase):
    header = "top fn checksum(message: bits[32] id=1) -> bits[32] {\n"

    def test_raw_constant_offset_and_input_order(self):
        text = (self.header + "  k: bits[32] = literal(value=5, id=2)\n"
                "  ret x: bits[32] = xor(message, k, id=3)\n}")
        with tempfile.TemporaryDirectory() as d:
            file = Path(d) / "example.ir"
            file.write_text(text)
            expected = tuple((2 << j) ^ ((5 >> j) & 1) for j in range(32))
            self.assertEqual(expected, symbolic(file)["forms"])

    def test_raw_distinguishes_nonlinear_lookalike(self):
        text = (self.header + "  shifted: bits[1] = bit_slice(message, start=1, width=1, id=2)\n"
                "  low: bits[1] = bit_slice(message, start=0, width=1, id=3)\n"
                "  product: bits[1] = and(low, shifted, id=4)\n"
                "  ret x: bits[32] = zero_ext(product, new_bit_count=32, id=5)\n}")
        with tempfile.TemporaryDirectory() as d:
            file = Path(d) / "nonlinear.ir"
            file.write_text(text)
            with self.assertRaisesRegex(ValueError, "Nonlinear AND"):
                symbolic(file)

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

    def test_constant_mask_allowed(self):
        text = (self.header + "  k: bits[32] = literal(value=5, id=2)\n"
                "  ret x: bits[32] = and(message, k, id=3)\n}")
        self.assertEqual(affine_ops(text, 32)["and"], 1)

    def test_full_affine_table_required(self):
        def lookup(values, width):
            return (self.header + f"  i: bits[{width}] = bit_slice(message, start=0, width={width}, id=2)\n"
                    + f"  t: bits[32][4] = literal(value=[{values}], id=3)\n"
                    + "  ret x: bits[32] = array_index(t, indices=[i], id=4)\n}")
        self.assertEqual(affine_ops(lookup("1, 3, 5, 7", 2), 32)["array_index"], 1)
        with self.assertRaisesRegex(ValueError, "Non-affine"):
            affine_ops(lookup("1, 3, 5, 6", 2), 32)
        with self.assertRaisesRegex(ValueError, "Unsupported"):
            affine_ops(lookup("1, 3, 5, 7", 3), 32)
