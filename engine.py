# Software Construction and Development Lab - Assignment 3
# The arithmetic. This file knows nothing about windows or buttons.
# Waleed Khan

from dataclasses import dataclass
from decimal import Decimal, getcontext

getcontext().prec = 28          # exact decimals, so 0.1 + 0.2 is 0.3
MAX_DIGITS = 15
TOO_BIG = Decimal("1e100")
OPERATORS = "+−×÷"


class CalcError(Exception):
    """A calculation that has no answer. Holds a title and a reason."""


@dataclass
class Number:
    value: Decimal
    dot: int | None = None      # which earlier answer it came from, if any


def work_out(a, op, b):
    """One single step, like 3 × 4."""
    if op == "+":
        return a + b
    if op == "−":
        return a - b
    if op == "×":
        return a * b
    if b == 0 and a == 0:
        raise CalcError("No single answer",
                        "Every number × 0 makes 0, so 0 ÷ 0 could be anything")
    if b == 0:
        raise CalcError("Can't divide by zero", f"No number × 0 makes {show(a)}")
    return a / b


def evaluate(tokens, steps=None):
    """Join two neighbours at a time. Each join goes into steps."""
    steps = [] if steps is None else steps
    row = [t if isinstance(t, str) else t.value for t in tokens]
    for group in ("×÷", "+−"):          # × and ÷ go first
        i = 1
        while i < len(row):
            if row[i] in group:
                steps.append((i, None))     # no answer yet
                answer = work_out(row[i - 1], row[i], row[i + 1])
                steps[-1] = (i, answer)
                row[i - 1:i + 2] = [answer]
            else:
                i += 2
    if abs(row[0]) >= TOO_BIG:
        raise CalcError("Too big", "The answer has more than 100 digits")
    return row[0]


def show(value):
    """Decimal to readable text: 15 digits, commas, powers of ten if needed."""
    if value == 0:
        return "0"
    value = Decimal(f"{value:.{MAX_DIGITS}g}").normalize()
    size = value.adjusted()
    if -7 <= size < MAX_DIGITS:
        return f"{value:,f}".replace("-", "−")
    digits = f"{value.scaleb(-size):f}".replace("-", "−")
    return f"{digits}e{size}"


class Calculator:
    def __init__(self):
        self.work = None        # (tokens, steps) of the last =, for the inside view
        self.clear()

    def clear(self):
        self.tokens = []        # finished part, always ends with an operator
        self.typing = ""        # the number being typed, as text
        self.number = None      # a finished number: an answer, a percent, a dot
        self.finished = ""      # the calculation shown after =
        self.note = ""          # a hint when a key makes no sense
        self.error = None       # (title, reason)

    # ---- one method for every key ----

    def press(self, key):
        """Handle one key. Returns (text, answer, dots used) after a good =."""
        if self.error:
            self.clear()
            if key in ("C", "⌫"):
                return None
        self.note = ""
        try:
            if key.isdigit() or key == ".":
                self.type(key)
            elif key in OPERATORS:
                self.operator(key)
            elif key == "=":
                return self.equals()
            else:
                {"C": self.clear, "⌫": self.backspace,
                 "%": self.percent, "±": self.negate}[key]()
        except CalcError as problem:
            self.clear()
            self.error = problem.args
        return None

    def current(self):
        if self.typing:
            return Number(Decimal(self.typing))
        return self.number

    def type(self, key):
        self.number, self.finished = None, ""
        if key == "." and "." in self.typing:
            self.note = "It already has a decimal point"
        elif sum(c.isdigit() for c in self.typing) >= MAX_DIGITS:
            self.note = f"{MAX_DIGITS} digits is the limit"
        elif key == ".":
            self.typing = (self.typing or "0") + "."
        elif self.typing in ("0", "-0"):
            self.typing = self.typing[:-1] + key
        else:
            self.typing += key

    def operator(self, op):
        number = self.current()
        if number:
            self.tokens += [number, op]
        elif self.tokens:
            self.tokens[-1] = op            # changed your mind: + becomes ×
        else:
            self.note = "Start with a number"
        self.typing, self.number, self.finished = "", None, ""

    def percent(self):
        number = self.current()
        if not number:
            self.note = "Percent of what? Type a number first"
            return
        part = number.value / 100
        if self.tokens and self.tokens[-1] in "+−":
            part *= evaluate(self.tokens[:-1])      # 200 + 10% means 10% of 200
        self.typing, self.number, self.finished = "", Number(part), ""

    def negate(self):
        if self.typing:
            self.typing = self.typing[1:] if self.typing[0] == "-" else "-" + self.typing
        elif self.number:
            self.number = Number(-self.number.value, self.number.dot)
            self.finished = ""
        else:
            self.note = "Type the number, then ±"

    def backspace(self):
        if self.typing:
            self.typing = self.typing[:-1]
            if self.typing == "-":
                self.typing = ""
        elif self.number:
            self.number, self.finished = None, ""
        elif self.tokens:
            self.tokens.pop()                       # remove the operator
            self.number = self.tokens.pop()         # and pick its number back up

    def equals(self):
        number = self.current()
        if not self.tokens:
            return None
        if not number:
            self.note = f"{self.tokens[-1]} needs a number after it"
            return None
        tokens = self.tokens + [number]
        text = self.as_text(tokens)
        self.work = (tokens, [])
        answer = evaluate(tokens, self.work[1])
        used = sorted({t.dot for t in tokens[::2] if t.dot is not None})
        self.clear()
        self.number, self.finished = Number(answer), text + " ="
        return text, answer, used

    def recall(self, dot, value):
        """Bring an earlier answer back as the current number."""
        if self.error:
            self.clear()
        self.typing, self.finished, self.note = "", "", ""
        self.number = Number(value, dot)

    # ---- what the screen should say ----

    @staticmethod
    def as_text(tokens):
        return " ".join(t if isinstance(t, str) else show(t.value) for t in tokens)

    def top_line(self):
        if self.error:
            return self.error[1]
        return self.note or self.finished or self.as_text(self.tokens)

    def main_line(self):
        if self.error:
            return self.error[0]
        if self.typing:
            whole, point, rest = self.typing.partition(".")
            return f"{Decimal(whole):,}".replace("-", "−") + point + rest
        if self.number:
            return show(self.number.value)
        if self.tokens:
            return show(self.tokens[-2].value)      # waiting for the next number
        return "0"
