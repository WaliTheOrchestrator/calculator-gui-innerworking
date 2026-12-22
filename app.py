# Software Construction and Development Lab - Assignment 3
# Dhaga: a calculator you can see inside. Run with: python app.py
# Every answer becomes a dot. Use an answer again and a thread ties the two.
# Waleed Khan

import math
import sys

from PyQt6.QtCore import QEasingCurve, QPointF, QRectF, Qt, QTimer, QVariantAnimation, pyqtSignal
from PyQt6.QtGui import QColor, QFontMetricsF, QPainter, QPainterPath, QPen
from PyQt6.QtWidgets import QApplication, QGridLayout, QHBoxLayout, QPushButton, QVBoxLayout, QWidget

import malang
from engine import OPERATORS, Calculator, show
from inside import Inside, watch
from theme import CLOTH, CREAM, FADED, MARIGOLD, NIGHT, STYLE, THREAD, font

GOLDEN_ANGLE = math.radians(137.508)    # the turn between seeds in a sunflower
MAX_DOTS = 60

KEYS = ["C", "⌫", "%", "÷",
        "7", "8", "9", "×",
        "4", "5", "6", "−",
        "1", "2", "3", "+",
        "±", "0", ".", "="]
KEYBOARD = {"*": "×", "x": "×", "/": "÷", "-": "−", ",": "."}

class Sky(QWidget):
    """Draws every answer as a dot, and a thread wherever one was reused."""
    picked = pyqtSignal(int)
    asked = pyqtSignal()            # someone clicked the malang

    def __init__(self):
        super().__init__()
        self.setMinimumHeight(215)
        self.setMouseTracking(True)
        self.dots = []              # (text, answer, ids of the answers it used)
        self.hover = self.selected = None
        self.empty_ring = False     # a calculation that had no answer
        self.saying = ""
        self.grow = 1.0
        self.turn, self.speed, self.whirls = 0.35, 0.0, 1
        self.whirl = QVariantAnimation(self)
        self.whirl.setStartValue(0.0)
        self.whirl.setEndValue(1.0)
        self.whirl.valueChanged.connect(self.whirl_step)
        self.motion = QVariantAnimation(self)
        self.motion.setDuration(850)
        self.motion.setStartValue(0.0)
        self.motion.setEndValue(1.0)
        self.motion.setEasingCurve(QEasingCurve.Type.OutCubic)
        self.motion.valueChanged.connect(self.step)

    def step(self, value):
        self.grow = value
        self.update()

    def dance(self, whirls):
        """Whirl this many times, robe lifting in the middle and settling at the end."""
        self.whirl.stop()
        self.whirls = min(whirls, 8)
        self.whirl.setDuration(700 + 500 * self.whirls)
        self.whirl.start()

    def whirl_step(self, part):
        smooth = part * part * (3 - 2 * part)
        self.turn = 0.35 + 2 * math.pi * self.whirls * smooth
        self.speed = math.sin(math.pi * part) ** 0.7 if 0 < part < 1 else 0.0
        self.update()

    def add(self, text, answer, used):
        self.dots.append((text, answer, used))
        self.selected = len(self.dots) - 1
        self.empty_ring = False
        self.motion.stop()
        self.motion.start()

    def place(self, i):
        """Dot i sits i golden angles round the centre. The sky turns as it grows."""
        count = len(self.dots) - 1 + self.grow
        far = 0.4 + 0.6 * math.sqrt((i + 0.35) / max(count + 0.35, 7))  # 1 is the edge
        angle = i * GOLDEN_ANGLE - count * 0.35
        return QPointF(self.width() / 2 + far * math.cos(angle) * (self.width() / 2 - 30),
                       self.height() / 2 + far * math.sin(angle) * (self.height() / 2 - 30))

    def dot_at(self, point):
        near = [(math.dist((p.x(), p.y()), (point.x(), point.y())), i)
                for i in range(len(self.dots)) for p in [self.place(i)]]
        return min(near)[1] if near and min(near)[0] < 14 else None

    def mouseMoveEvent(self, event):
        self.hover = self.dot_at(event.position())
        self.setCursor(Qt.CursorShape.ArrowCursor
                       if self.hover is None and not self.on_malang(event.position())
                       else Qt.CursorShape.PointingHandCursor)
        self.update()

    def leaveEvent(self, event):
        self.hover = None
        self.update()

    def mousePressEvent(self, event):
        i = self.dot_at(event.position())
        if i is not None:
            self.picked.emit(i)
        elif self.on_malang(event.position()):
            self.asked.emit()

    def on_malang(self, point):
        middle = QRectF(self.rect()).center()
        return math.dist((point.x(), point.y()), (middle.x(), middle.y())) < self.height() * 0.17

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(NIGHT)
        p.drawRoundedRect(QRectF(self.rect()), 20, 20)
        middle = QRectF(self.rect()).center()
        tall = self.height() * 0.31
        if not self.dots and not self.empty_ring and not self.saying:
            self.words(p, "Every answer becomes a dot. Click a dot to use it again.\n"
                          "Click the malang to ask about a number.")

        newest = len(self.dots) - 1
        p.setOpacity(0.25 if self.empty_ring else 1)
        for i, (_, _, used) in enumerate(self.dots):        # threads go under the dots
            for source in used:
                self.draw_thread(p, self.place(source), self.place(i),
                                 self.grow if i == newest else 1)
        for i in range(len(self.dots)):
            size = 4.5 + (2.5 * self.grow if i == newest else 0)
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(MARIGOLD if i in (newest, self.selected, self.hover) else CREAM)
            p.drawEllipse(self.place(i), size, size)
            if i == self.selected:
                p.setBrush(Qt.BrushStyle.NoBrush)
                p.setPen(QPen(MARIGOLD, 1.3))
                p.drawEllipse(self.place(i), size + 5, size + 5)
        p.setOpacity(1)
        malang.draw(p, middle, tall, self.turn, self.speed)
        if self.empty_ring:
            p.setBrush(Qt.BrushStyle.NoBrush)
            p.setPen(QPen(THREAD, 2, Qt.PenStyle.DotLine))
            p.drawEllipse(middle, tall * 0.72, tall * 0.72)
        elif self.hover is not None:
            text, answer, _ = self.dots[self.hover]
            self.draw_label(p, self.place(self.hover), f"{text} = {show(answer)}")
        elif self.selected is not None:
            self.draw_label(p, self.place(self.selected), show(self.dots[self.selected][1]))
        if self.saying:
            self.words(p, self.saying)

    def words(self, p, text):
        area = QRectF(16, self.height() - 52, self.width() - 32, 42)
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(NIGHT)
        p.drawRect(area)
        p.setPen(CREAM if self.saying else FADED)
        p.setFont(font(15 if self.saying else 14))
        p.drawText(area, Qt.AlignmentFlag.AlignCenter | Qt.TextFlag.TextWordWrap, text)

    def draw_thread(self, p, start, end, amount):
        path = QPainterPath(start)
        path.quadTo((start + end) / 2 + QPointF(0, 16), end)    # it hangs a little
        pen = QPen(THREAD, 2)
        pen.setDashPattern([path.length() / 2 * amount + 0.01, 10000])
        p.setBrush(Qt.BrushStyle.NoBrush)
        p.setPen(pen)
        p.drawPath(path)

    def draw_label(self, p, at, text):
        p.setFont(font(14))
        wide = QFontMetricsF(p.font()).horizontalAdvance(text) + 18
        x = min(max(at.x() - wide / 2, 6), self.width() - wide - 6)
        y = at.y() - 41 if at.y() > 52 else at.y() + 17
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(CLOTH)
        p.drawRoundedRect(QRectF(x, y, wide, 24), 12, 12)
        p.setPen(CREAM)
        p.drawText(QRectF(x, y, wide, 24), Qt.AlignmentFlag.AlignCenter, text)


class Display(QWidget):
    """The calculation in small text, the number in large text."""

    def __init__(self):
        super().__init__()
        self.setFixedHeight(104)
        self.top, self.main, self.wrong = "", "0", False

    def say(self, top, main, wrong):
        self.top, self.main, self.wrong = top, main, wrong
        self.update()

    def paintEvent(self, event):
        p = QPainter(self)
        area = QRectF(self.rect()).adjusted(6, 4, -6, -4)
        self.line(p, area.adjusted(0, 0, 0, -66), self.top, 16, 11, FADED)
        self.line(p, area.adjusted(0, 28, 0, 0), self.main, 52, 20,
                  QColor("#FF9A86") if self.wrong else CREAM)

    def line(self, p, area, text, size, smallest, colour):
        while size > smallest and QFontMetricsF(font(size)).horizontalAdvance(text) > area.width():
            size -= 1                                       # shrink until it fits
        p.setFont(font(size))
        p.setPen(colour)
        text = QFontMetricsF(p.font()).elidedText(text, Qt.TextElideMode.ElideLeft, area.width())
        p.drawText(area, Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter, text)


class Window(QWidget):
    def __init__(self):
        super().__init__(objectName="window")
        self.setWindowTitle("Dhaga")
        self.setStyleSheet(STYLE)
        self.calc = Calculator()
        self.sky, self.display = Sky(), Display()
        self.sky.picked.connect(self.use_dot)
        self.sky.asked.connect(self.ask)

        grid = QGridLayout()
        grid.setSpacing(9)
        self.buttons = {}
        for i, key in enumerate(KEYS):
            button = QPushButton(key)
            button.setFont(font(23))
            button.setMinimumHeight(56)
            button.setFocusPolicy(Qt.FocusPolicy.NoFocus)
            kind = ("op" if key in OPERATORS else "equals" if key == "=" else
                    "tool" if key in "C⌫%" else "number")
            button.setProperty("kind", kind)
            button.clicked.connect(lambda _, k=key: self.press(k))
            grid.addWidget(button, i // 4, i % 4)
            self.buttons[key] = button

        self.toggle = QPushButton()
        self.toggle.setProperty("kind", "small")
        self.toggle.setFont(font(15))
        self.toggle.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.toggle.clicked.connect(lambda: self.open_inside(self.inside.isHidden()))

        calculator = QWidget()
        calculator.setFixedWidth(372)
        column = QVBoxLayout(calculator)
        column.setContentsMargins(0, 0, 0, 0)
        column.setSpacing(8)
        column.addWidget(self.sky, 1)
        column.addWidget(self.display)
        column.addLayout(grid)
        column.addWidget(self.toggle)

        self.inside = Inside()
        across = QHBoxLayout(self)
        across.setContentsMargins(14, 14, 14, 14)
        across.setSpacing(18)
        across.addWidget(calculator)
        across.addWidget(self.inside, 1)
        self.room = QApplication.primaryScreen().availableGeometry()    # without the taskbar
        self.open_inside(True)
        self.move(self.room.center().x() - self.width() // 2, self.room.top() + 6)
        self.refresh()

    def open_inside(self, wanted):
        self.inside.setVisible(wanted)
        self.toggle.setText("Close the inside" if wanted else "Look inside")
        self.setMinimumSize(960 if wanted else 400, 720)
        self.setMaximumWidth(16777215 if wanted else 400)
        self.resize(1040 if wanted else 400, min(800, self.room.height() - 48))

    def press(self, key):
        self.sky.saying = ""
        before = self.calc.work
        result, ran = watch(self.calc.press, key)
        self.inside.show_code(key, ran)
        if self.calc.work is not before:
            self.inside.tree.play(*self.calc.work)
            if not self.calc.error:
                self.sky.dance(len(self.calc.work[1]))
        self.sky.empty_ring = self.calc.error is not None
        if result:
            if len(self.sky.dots) == MAX_DOTS:      # full sky: start a fresh one
                self.sky.dots.clear()
                result = (result[0], result[1], [])
            self.sky.add(*result)
            self.calc.number.dot = self.sky.selected
        elif self.calc.number is None or self.calc.number.dot is None:
            self.sky.selected = None
        self.refresh()

    def ask(self):
        number = self.calc.current()
        if self.calc.error:
            self.sky.saying = "I stopped too. There is no step after this one."
        elif number:
            self.sky.saying = malang.tell(number.value)
            self.sky.dance(1)
        else:
            self.sky.saying = "Give me a number and ask again."
        self.sky.update()

    def use_dot(self, i):
        self.sky.saying = ""
        _, ran = watch(self.calc.recall, i, self.sky.dots[i][1])
        self.inside.show_code("a dot", ran)
        self.sky.empty_ring = False
        self.sky.selected = i
        self.refresh()

    def refresh(self):
        self.display.say(self.calc.top_line(), self.calc.main_line(), self.calc.error is not None)
        self.inside.show_memory(self.calc)
        self.sky.update()

    def keyPressEvent(self, event):
        key = {Qt.Key.Key_Return: "=", Qt.Key.Key_Enter: "=", Qt.Key.Key_Backspace: "⌫",
               Qt.Key.Key_Escape: "C", Qt.Key.Key_Delete: "C"}.get(event.key())
        key = key or KEYBOARD.get(event.text(), event.text())
        if key in self.buttons:
            self.flash(self.buttons[key])
            self.press(key)

    def flash(self, button):
        """Show the on-screen key going down when the real key is pressed."""
        for state, delay in ((True, 0), (False, 110)):
            QTimer.singleShot(delay, lambda s=state: (button.setProperty("down", s),
                              button.style().unpolish(button), button.style().polish(button)))


if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    window = Window()
    window.show()
    sys.exit(app.exec())
