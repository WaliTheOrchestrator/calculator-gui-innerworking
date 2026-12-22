# The colours and letters. Green and marigold of a shrine, red of its threads.
# Waleed Khan

from PyQt6.QtGui import QColor, QFont

NIGHT, CLOTH, FADED = QColor("#0B211C"), QColor("#13352C"), QColor("#9DB5A6")
CREAM, MARIGOLD, THREAD = QColor("#F1E8D3"), QColor("#F0A92B"), QColor("#D8432F")
FONTS = ["Bahnschrift", "Barlow", "Segoe UI", "DejaVu Sans"]

STYLE = """
QWidget#window { background: #13352C; }
QPushButton { border: none; border-radius: 16px; font-size: 23px;
              background: #F1E8D3; color: #13352C; }
QPushButton:hover { background: #FFF9EA; }
QPushButton:pressed, QPushButton[down="true"] { background: #CFC4A8; }
QPushButton[kind="tool"] { background: #24513F; color: #F1E8D3; }
QPushButton[kind="tool"]:hover { background: #2F654F; }
QPushButton[kind="tool"]:pressed, QPushButton[kind="tool"][down="true"] { background: #1B4033; }
QPushButton[kind="op"] { background: #F0A92B; font-size: 27px; }
QPushButton[kind="op"]:hover { background: #FFBD4A; }
QPushButton[kind="op"]:pressed, QPushButton[kind="op"][down="true"] { background: #C98A1B; }
QPushButton[kind="equals"] { background: #C23A28; color: #FFF6E6; font-size: 27px; }
QPushButton[kind="equals"]:hover { background: #D8432F; }
QPushButton[kind="equals"]:pressed, QPushButton[kind="equals"][down="true"] { background: #992C1D; }
QPushButton[kind="small"] { background: #24513F; color: #F1E8D3; font-size: 15px;
                            border-radius: 11px; padding: 6px 13px; }
QPushButton[kind="small"]:hover { background: #2F654F; }
QPushButton[kind="small"]:disabled { background: #17402F; color: #6F8D7E; }
QPushButton[kind="small"]:checked { background: #F0A92B; color: #13352C; }
QTextBrowser { background: #0B211C; border: none; border-radius: 14px; padding: 10px; }
QScrollBar:vertical { background: transparent; width: 9px; }
QScrollBar::handle:vertical { background: #2F654F; border-radius: 4px; min-height: 30px; }
QScrollBar::add-line, QScrollBar::sub-line { height: 0; }
"""


def font(size):
    f = QFont()
    f.setFamilies(FONTS)
    f.setPixelSize(size)
    return f
