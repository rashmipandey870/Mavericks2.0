# Add `click.Duration` Parameter Type

Implement a new `Duration` parameter type in `click` that parses human-readable duration strings into `datetime.timedelta` objects.

## Requirements

1. **Public API**:
   - Define `class Duration(ParamType)` in `src/click/types.py` and re-export it as `click.Duration` in `src/click/__init__.py`.
   - Set `name = "duration"` on `Duration`.
   - Provide `DURATION: t.Final[Duration] = Duration()` in `src/click/types.py` and re-export `click.DURATION` in `src/click/__init__.py`.

2. **Supported Input Formats** (`Duration.convert(self, value, param, ctx)`):
   - If `value` is already a `datetime.timedelta`, return it if `value >= timedelta(0)`, otherwise call `self.fail(...)`.
   - If `value` is an `int` or `float` (and not a `bool`), treat as seconds and return `timedelta(seconds=value)` if `value >= 0`, otherwise call `self.fail(...)`.
   - If `value` is a `str`, strip whitespace. If plain numeric (e.g. `"30"`, `"2.5"`), return `timedelta(seconds=float(value))`.
   - Otherwise parse one or more `<number><unit>` tokens (case-insensitive, optional whitespace between tokens), supporting:
     - `ms`: milliseconds
     - `s`: seconds
     - `m`: minutes
     - `h`: hours
     - `d`: days
     - `w`: weeks
   - Examples: `"1h30m"` -> `timedelta(hours=1, minutes=30)`, `"45s"` -> `timedelta(seconds=45)`, `"2d"` -> `timedelta(days=2)`, `"500ms"` -> `timedelta(milliseconds=500)`, `"1.5h"` -> `timedelta(hours=1.5)`.

3. **Error Handling**:
   - Reject booleans, negative values, empty/whitespace strings, unknown units, and malformed strings (e.g. `"1h30"`, `"abc"`, `"-5m"`) via `self.fail(f"{value!r} is not a valid duration.", param, ctx)` (raising `click.BadParameter`).
