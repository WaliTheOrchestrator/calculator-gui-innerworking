# Tests that the inside view tells the truth. No window appears.
# Waleed Khan

import math
import os
import random
import unittest
from decimal import Decimal

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PyQt6.QtCore import Qt
from PyQt6.QtTest import QTest
from PyQt6.QtWidgets import QApplication

import app as dhaga
from engine import Calculator
from inside import watch
from malang import factors, tell

application = QApplication.instance() or QApplication([])


class TestInside(unittest.TestCase):
    def setUp(self):
        self.window = dhaga.Window()

    def click(self, keys):
        for key in keys:
            QTest.mouseClick(self.window.buttons[key], Qt.MouseButton.LeftButton)

    def test_every_button_works(self):
        self.click(dhaga.KEYS)

    def test_keyboard_gives_the_same_answer(self):
        QTest.keyClicks(self.window, "12.5*8-4/2")
        QTest.keyClick(self.window, Qt.Key.Key_Return)
        self.assertEqual(self.window.display.main, "98")

    def test_reused_answer_is_tied(self):
        self.click("12+30=")
        self.window.use_dot(0)
        self.click("×2=")
        self.assertEqual(self.window.sky.dots[1][2], [0])

    def test_drawing_ends_at_the_real_answer(self):
        for _ in range(300):
            keys = "".join(f"{random.randint(1, 99)}{random.choice('+−×÷')}"
                           for _ in range(random.randint(1, 7))) + "3="
            self.click("C" + keys)
            tree = self.window.inside.tree
            self.assertEqual(tree.joins[-1].value, self.window.calc.number.value, keys)
            self.assertEqual(len(tree.joins), len(tree.leaves) - 1)

    def test_order_of_steps(self):
        self.click("2+3×4=")
        self.assertEqual([n.op for n in self.window.inside.tree.joins], ["×", "+"])

    def test_float_comparison(self):
        for keys, expected in (("0.1+0.2=", "0.30000000000000004"), ("2+3=", ""), ("1÷3=", "")):
            self.click("C" + keys)
            tree = self.window.inside.tree
            self.assertEqual(tree.as_float(tree.joins[-1]), expected)

    def test_only_lines_that_ran_are_lit(self):
        calc = Calculator()
        for key in "6÷0":
            calc.press(key)
        _, ran = watch(calc.press, "=")
        names = [code.co_name for code in ran]
        self.assertEqual(names[:2], ["press", "equals"])
        self.assertIn("work_out", names)
        html = self.window.inside.listing(next(c for c in ran if c.co_name == "work_out"),
                                          next(v for c, v in ran.items() if c.co_name == "work_out"))
        lit = [l for l in html.split("\n") if "•" in l]
        self.assertTrue(any("divide by zero" in l for l in lit))
        self.assertFalse(any("return a / b" in l for l in lit))

    def test_malang_tells_the_truth(self):
        for number, expected in (("42", "42 is made of 2 × 3 × 7."), ("7", "7 is prime"),
                                 ("144", "12 × 12"), ("28", "perfect"), ("0.3", "3/10. Binary can never"),
                                 ("0.75", "3/4. Binary can write"), ("1", "One."),
                                 ("999999999989", "is prime"), ("999999999999999", "15 digits")):
            self.assertIn(expected, tell(Decimal(number)), number)
        self.assertIn("keeps going", tell(Decimal(1) / 3))
        for n in range(2, 500):                 # factors must multiply back and be prime
            parts = factors(n)
            self.assertEqual(math.prod(parts), n)
            self.assertTrue(all(all(q % d for d in range(2, q)) for q in set(parts)))

    def test_malang_can_always_be_asked(self):
        for keys in ("", "5", "5+", "6÷0=", "C1÷3=", "8×7="):
            self.click(keys)
            self.window.ask()
            self.assertTrue(self.window.sky.saying)
            self.window.grab()

    def test_stepping_stays_in_range(self):
        self.click("6÷0=")
        tree = self.window.inside.tree
        for move in [tree.back] * 5 + [tree.forward] * 5:
            move()
            tree.grab()
        self.assertEqual(tree.seen, 1)


if __name__ == "__main__":
    unittest.main()
