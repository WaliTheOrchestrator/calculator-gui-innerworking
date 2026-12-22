# The view behind the keys. It shows three true things about the calculator:
#   1. how the last answer was worked out, one join at a time
#   2. what the engine is remembering right now
#   3. which lines of engine.py really ran for the last key
# Waleed Khan

import inspect
import sys
from collections import Counter
from decimal import Decimal
from html import escape

from PyQt6.QtCore import QPointF, QRectF, Qt, QTimer
from PyQt6.QtGui import QColor, QFontMetricsF, QPainter, QPainterPath, QPen
from PyQt6.QtWidgets import QHBoxLayout, QLabel, QPushButton, QTextBrowser, QVBoxLayout, QWidget

import engine
from engine import show
from theme import CREAM, FADED, MARIGOLD, NIGHT, THREAD, font

HELPERS = {"show", "as_text", "__init__"}       # only make text, so not listed
MONO = "Consolas, 'Cascadia Mono', 'DejaVu Sans Mono', monospace"


def watch(function, *args):
    """Call a function and note every line of engine.py that runs meanwhile."""
    ran = {}                                    # code object -> how often each line ran

    def on_call(frame, event, arg):
        code = frame.f_code
        if code.co_filename != engine.__file__ or code.co_name in HELPERS or "<" in code.co_name:
            return None
        lines = ran.setdefault(code, Counter())

        def on_line(frame, event, arg):
            if event == "line":
                lines[frame.f_lineno] += 1
            return on_line
        return on_line

    before = sys.gettrace()
    sys.settrace(on_call)
    try:
        return function(*args), ran
    finally:
        sys.settrace(before)


class Node:
    """A number in the drawing. Joined numbers remember what they came from."""

    def __init__(self, value, x, level=0, op="", left=None, right=None):
        self.value, self.x, self.level = value, x, level
        self.op, self.left, self.right = op, left, right


class Tree(QWidget):
    """The calculation as numbers tied together, first join at the top."""

    def __init__(self):
        super().__init__()
        self.setMinimumHeight(230)
        self.leaves, self.joins, self.reasons = [], [], []
        self.seen = 0
        self.changed = lambda: None
        self.timer = QTimer(self)
        self.timer.setInterval(1000)
        self.timer.timeout.connect(self.next)

    def play(self, tokens, steps):
        numbers = tokens[::2]
        self.leaves = [Node(n.value, (i + 0.5) / len(numbers)) for i, n in enumerate(numbers)]
        self.joins, self.reasons = [], []
        row = [t if isinstance(t, str) else self.leaves[i // 2] for i, t in enumerate(tokens)]
        for i, answer in steps:                 # repeat exactly what evaluate() did
            left, op, right = row[i - 1:i + 2]
            waiting = set(row[1::2])
            node = Node(answer, (left.x + right.x) / 2, max(left.level, right.level) + 1,
                        op, left, right)
            self.reasons.append("because × and ÷ go before + and −"
                                if op in "×÷" and waiting & set("+−") else
                                "working left to right" if len(row) > 3 else "")
            row[i - 1:i + 2] = [node]
            self.joins.append(node)
        self.replay()

    def replay(self):
        self.go(0)
        self.timer.start()

    def next(self):
        self.go(self.seen + 1)

    def back(self):
        self.timer.stop()
        self.go(self.seen - 1)

    def forward(self):
        self.timer.stop()
        self.go(self.seen + 1)

    def go(self, seen):
        self.seen = max(0, min(seen, len(self.joins)))
        if self.seen == len(self.joins):
            self.timer.stop()
        self.changed()
        self.update()

    def caption(self):
        if not self.joins:
            return "Press = and watch the answer being worked out."
        if self.seen == 0:
            return f"{len(self.leaves)} numbers, {len(self.joins)} to join"
        node, reason = self.joins[self.seen - 1], self.reasons[self.seen - 1]
        sum_ = f"{show(node.left.value)} {node.op} {show(node.right.value)}"
        if node.value is None:
            return f"{sum_} has no answer, so everything stops here."
        text = f"Step {self.seen} of {len(self.joins)}: {sum_} = {show(node.value)}"
        if self.seen == len(self.joins):
            other = self.as_float(node)
            if other:
                return f"{text}. Ordinary floats would say {other}."
        return f"{text}, {reason}" if reason else text

    def as_float(self, top):
        """The same sum in ordinary floating point, if it comes out wrong."""
        def work(node):
            if not node.left:
                return float(node.value)
            a, b = work(node.left), work(node.right)
            return a + b if node.op == "+" else a - b if node.op == "−" else \
                a * b if node.op == "×" else a / b
        exact = Decimal(show(top.value).replace(",", "").replace("−", "-"))
        if exact != top.value:                  # we had to round it too, so no boasting
            return ""
        try:
            other = repr(work(top))
        except (OverflowError, ZeroDivisionError):
            return ""
        return "" if Decimal(other) == exact else other.replace("-", "−")

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(NIGHT)
        p.drawRoundedRect(QRectF(self.rect()), 20, 20)
        if not self.leaves:
            return
        deepest = max((n.level for n in self.joins), default=1)
        gap = min((self.height() - 66) / deepest, 84)
        top = (self.height() - gap * deepest) / 2
        wide = min((self.width() - 30) / len(self.leaves) - 6, 170)
        size = 19 if len(self.leaves) < 7 else 14

        def at(node):
            return QPointF(15 + node.x * (self.width() - 30), top + node.level * gap)

        shown = self.joins[:self.seen]
        used = {id(child) for n in shown for child in (n.left, n.right)}
        for node in shown:
            for child in (node.left, node.right):
                start, end = at(child), at(node)
                path = QPainterPath(start)
                path.cubicTo(QPointF(start.x(), end.y()), QPointF(start.x(), end.y()), end)
                p.setBrush(Qt.BrushStyle.NoBrush)
                p.setPen(QPen(THREAD, 2))
                p.drawPath(path)
        for node in self.leaves + shown:
            latest = bool(shown) and node is shown[-1]
            self.bead(p, at(node), node, wide, size, latest, id(node) in used)

    def bead(self, p, at, node, wide, size, latest, used):
        letters = font(size)
        measure = QFontMetricsF(letters)
        text = "none" if node.value is None else show(node.value)
        label = text
        if measure.horizontalAdvance(text) > wide - 18:      # too long: about this much
            label = f"{node.value:.1e}".replace("e+", "e").replace("-", "−")
        w = max(measure.horizontalAdvance(label) + (24 if wide > 60 else 10), 36)
        box = QRectF(at.x() - w / 2, at.y() - 16, w, 32)
        fill = THREAD if node.value is None else MARIGOLD if latest else CREAM
        if used:
            fill = QColor("#2F5F4D")
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(fill)
        p.drawRoundedRect(box, 16, 16)
        p.setFont(letters)
        p.setPen(CREAM if used or node.value is None else NIGHT)
        p.drawText(box, Qt.AlignmentFlag.AlignCenter, label)
        if node.op:                             # the operator sits just above its answer
            p.setFont(font(23))
            p.setPen(MARIGOLD)
            p.drawText(QRectF(at.x() - 20, at.y() - 43, 40, 26), Qt.AlignmentFlag.AlignCenter, node.op)


class Inside(QWidget):
    def __init__(self):
        super().__init__()
        self.tree = Tree()
        self.tree.changed = self.tree_changed
        self.caption = self.label(16, CREAM)
        self.caption.setFixedHeight(42)
        self.back = self.button("Back", self.tree.back)
        self.next = self.button("Next", self.tree.forward)
        self.again = self.button("Play again", self.tree.replay)
        self.memory = self.label(14, CREAM)
        self.memory.setTextFormat(Qt.TextFormat.RichText)
        self.memory.setFixedHeight(62)
        self.heading = self.label(16, CREAM)
        self.code = QTextBrowser()
        self.code.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.code.setLineWrapMode(QTextBrowser.LineWrapMode.NoWrap)
        self.code.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.tabs = QHBoxLayout()
        self.tabs.setSpacing(6)

        controls = QHBoxLayout()
        controls.setSpacing(6)
        controls.addWidget(self.caption, 1)
        for button in (self.back, self.next, self.again):
            controls.addWidget(button)
        column = QVBoxLayout(self)
        column.setContentsMargins(0, 0, 0, 0)
        column.setSpacing(8)
        column.addWidget(self.tree, 4)
        column.addLayout(controls)
        column.addWidget(self.memory)
        column.addWidget(self.heading)
        column.addLayout(self.tabs)
        column.addWidget(self.code, 5)
        self.tree_changed()
        self.heading.setText("Press any key to see the code that runs.")

    def label(self, size, colour):
        label = QLabel()
        label.setFont(font(size))
        label.setWordWrap(True)
        label.setStyleSheet(f"color: {colour.name()};")
        return label

    def button(self, text, action):
        button = QPushButton(text)
        button.setProperty("kind", "small")
        button.setFont(font(15))
        button.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        button.clicked.connect(lambda: action())
        return button

    def tree_changed(self):
        self.caption.setText(self.tree.caption())
        self.back.setEnabled(self.tree.seen > 0)
        self.next.setEnabled(self.tree.seen < len(self.tree.joins))
        self.again.setEnabled(bool(self.tree.joins))

    def show_memory(self, calc):
        tokens = [f'"{t}"' if isinstance(t, str) else show(t.value) for t in calc.tokens]
        rows = {"tokens": "[" + ", ".join(tokens) + "]", "typing": f'"{calc.typing}"',
                "number": show(calc.number.value) if calc.number else "None"}
        self.memory.setText(f'<div style="font-family: {MONO}">' + "<br>".join(
            f'<span style="color:{FADED.name()}">self.{name} =</span> {escape(value[-58:])}'
            for name, value in rows.items()) + "</div>")

    def show_code(self, key, ran):
        """One tab for each method that ran, in the order they were called."""
        while self.tabs.count():
            item = self.tabs.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        self.heading.setText(f"You pressed {key}. These methods ran; the bright lines are the ones used."
                             if key != "a dot" else
                             "You clicked a dot. The bright lines are the ones used.")
        buttons = {}
        for code in ran:
            button = self.button(code.co_name, lambda c=code: pick(c))
            button.setCheckable(True)
            self.tabs.addWidget(button)
            buttons[code] = button
        self.tabs.addStretch(1)

        def pick(chosen):
            for code, button in buttons.items():
                button.setChecked(code is chosen)
            self.code.setHtml(self.listing(chosen, ran[chosen]))

        names = {code.co_name: code for code in ran}
        first = names.get("evaluate") if key == "=" else None
        others = [c for c in ran if c.co_name not in ("press", "clear", "current")]
        pick(first or (others or list(ran))[0])

    @staticmethod
    def listing(code, counts):
        lines, start = inspect.getsourcelines(code)
        indent = len(lines[0]) - len(lines[0].lstrip())
        html = []
        for number, line in enumerate(lines, start):
            times = counts.get(number, 0)
            colour = CREAM.name() if times or number == start else "#6F8D7E"
            mark = f"{times}×" if times > 1 else "•" if times else ""
            html.append(f'<span style="color:{MARIGOLD.name()}">{mark:>3} </span>'
                        f'<span style="color:{colour}">{escape(line[indent:].rstrip())}</span>')
        return f'<pre style="font-family: {MONO}; font-size: 13px">' + "\n".join(html) + "</pre>"
