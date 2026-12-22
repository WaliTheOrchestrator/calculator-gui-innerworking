# Tests for engine.py. Run with: python -m unittest -v
# Waleed Khan

import random
import unittest
from fractions import Fraction

from engine import Calculator


def run(keys):
    calc = Calculator()
    for key in keys.replace("<", "⌫").replace("*", "×").replace("/", "÷").replace("-", "−"):
        calc.press(key)
    return calc


class TestCalculator(unittest.TestCase):
    def check(self, keys, expected):
        self.assertEqual(run(keys).main_line(), expected, keys)

    def test_basic_operations(self):
        self.check("12+30=", "42")
        self.check("5-8=", "−3")
        self.check("7*6=", "42")
        self.check("22/7=", "3.14285714285714")

    def test_multiply_before_add(self):
        self.check("2+3*4=", "14")
        self.check("20-12/4*2=", "14")

    def test_decimals_are_exact(self):
        self.check("0.1+0.2=", "0.3")
        self.check("1/3*3=", "1")
        self.check(".5*4=", "2")
        self.check("1..5+1=", "2.5")

    def test_percent(self):
        self.check("50%", "0.5")
        self.check("200+10%=", "220")
        self.check("200-10%=", "180")
        self.check("200*10%=", "20")

    def test_sign(self):
        self.check("5±*3=", "−15")
        self.check("5±±", "5")

    def test_clear_and_backspace(self):
        self.check("123<", "12")
        self.check("1<<<", "0")
        self.check("12+<5", "5")
        self.check("99+1C", "0")
        self.check("5±<", "0")

    def test_divide_by_zero(self):
        self.check("6/0=", "Can't divide by zero")
        self.assertEqual(run("6/0=").top_line(), "No number × 0 makes 6")
        self.check("0/0=", "No single answer")
        self.check("6/0.00+1=", "Can't divide by zero")
        self.check("6/0=8", "8")

    def test_invalid_input(self):
        self.assertEqual(run("+").top_line(), "Start with a number")
        self.assertEqual(run("5+=").top_line(), "+ needs a number after it")
        self.check("5+=", "5")
        self.assertEqual(run("%").main_line(), "0")
        self.check("5+*3=", "15")
        self.check("1234567890123456789", "123,456,789,012,345")
        self.check("=", "0")

    def test_continue_from_answer(self):
        self.check("2+3=*4=", "20")
        self.check("2+3=7", "7")

    def test_very_large(self):
        self.check("*".join(["999999999999999"] * 2) + "=", "9.99999999999998e29")
        self.check("*".join(["999999999999999"] * 7) + "=", "Too big")

    def test_random_keys_never_crash(self):
        for _ in range(60000):
            calc = Calculator()
            for key in random.choices("0123456789.+−×÷=%±C⌫", k=random.randint(1, 25)):
                calc.press(key)
                calc.top_line(), calc.main_line()

    def test_random_sums_match_exact_fractions(self):
        python = {"+": "+", "−": "-", "×": "*", "÷": "/"}
        for _ in range(20000):
            keys, exact = "7", "Fraction(7)"
            for _ in range(random.randint(1, 4)):
                op, n = random.choice("+−×÷"), random.randint(1, 99)
                keys += f"{op}{n}"
                exact += f"{python[op]}Fraction({n})"
            answer = Fraction(run(keys + "=").number.value)
            self.assertLess(abs(answer - eval(exact)), Fraction(1, 10**15), keys)


if __name__ == "__main__":
    unittest.main()
