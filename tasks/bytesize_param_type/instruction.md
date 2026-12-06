# Add `click.ByteSize` Parameter Type

Implement a new `ByteSize` parameter type in `click` for parsing human-readable byte size strings into integer byte counts.

## Requirements

1. **Public API**:
   - Define `class ByteSize(ParamType)` in `src/click/types.py` and re-export it as `click.ByteSize` in `src/click/__init__.py`.
   - Set `name = "bytesize"` on `ByteSize`.
   - Provide `BYTE_SIZE: t.Final[ByteSize] = ByteSize()` in `src/click/types.py` and re-export `click.BYTE_SIZE` in `src/click/__init__.py`.

2. **Supported Input Formats** (`ByteSize.convert(self, value, param, ctx)`):
   - If `value` is already an `int` (and not a `bool`), return `value` if `value >= 0`, otherwise call `self.fail(...)`.
   - If `value` is a `str`, strip leading/trailing whitespace. Reject empty strings.
   - Parse a non-negative integer or floating-point number followed by optional whitespace and an optional unit suffix.
   - Supported units (case-insensitive):
     - Bytes: `""` (no unit) or `"B"` -> `1`
     - SI decimal units (base 1000): `"KB"` (`1000`), `"MB"` (`1000**2`), `"GB"` (`1000**3`), `"TB"` (`1000**4`), `"PB"` (`1000**5`)
     - IEC binary units (base 1024): `"KiB"` (`1024`), `"MiB"` (`1024**2`), `"GiB"` (`1024**3`), `"TiB"` (`1024**4`), `"PiB"` (`1024**5`)
   - Return `int(number * multiplier)`.

3. **Error Handling**:
   - Reject booleans, negative numbers, `NaN`/`inf`, empty strings, unknown units (e.g. `"10XB"`), and non-numeric strings by calling `self.fail(f"{value!r} is not a valid byte size.", param, ctx)` (which raises `click.BadParameter`).
