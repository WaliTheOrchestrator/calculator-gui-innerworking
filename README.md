# Dhaga

A calculator you can see inside. *Dhaga* is Urdu for thread.

![Dhaga working out a few sums](docs/demo.gif)

Most calculators hide everything between the key and the answer. This one shows it, live:

- **The working.** Press `=` and the numbers are tied together one step at a time, in the order the program really does it. Step back and forth, or play it again.
- **The code.** Every key shows the methods that ran, with the exact lines used lit up and counted. Try `5 + 6 ÷ 0 =` and see the line where it stops.
- **The memory.** What the engine is holding at this moment.

It also remembers. Every answer becomes a dot, and a red thread ties it to any answer that was made from it. Click a dot to use it again.

In the middle stands a malang, a wandering dervish. He whirls once for each step of the sum, up to eight. Click him and he tells you something true about your number.

## Run it

Needs Python 3.10 or newer.

```
pip install -r requirements.txt
python app.py
```

Keyboard: digits, `+ - * / . %`, `Enter` for =, `Backspace`, `Esc` to clear.

## How it is made

| File | Job |
|---|---|
| `engine.py` | The arithmetic. Knows nothing about windows. |
| `inside.py` | The view behind the keys |
| `malang.py` | The dervish, and what he knows about numbers |
| `app.py` | The window, the keys and the dots |
| `theme.py` | Colours and fonts |

The lit lines are not a script. `inside.py` uses Python's `sys.settrace` to record which lines of `engine.py` run while a key is handled. A loop's own line can count one extra, because Python checks it once more before leaving.

Numbers use `Decimal`, so 0.1 + 0.2 is 0.3. When ordinary floating point would have got a sum wrong, the caption tells you what it would have said.

## Tests

```
python -m unittest
```

22 tests, including 60,000 random key sequences and 20,000 sums checked against exact fractions.

Made by Waleed Khan, UET Peshawar.
