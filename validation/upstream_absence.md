# Upstream Feature Absence Evidence (`pallets/click` @ `8.5.1`)

- **Repository**: `https://github.com/pallets/click`
- **Tag**: `8.5.1`
- **Base Commit (`git rev-parse HEAD`)**: `cf19179e8e2fd54c601378cec9e0d21bb12b6fb1`

All 5 target features were checked against the full repository at `cf19179e8e2fd54c601378cec9e0d21bb12b6fb1` using `git grep`. Every search returned 0 matches (exit code 1):

| Feature ID | Search Command | Matches | Status |
|---|---|---|---|
| `bytesize_param_type` | `git grep -i "bytesize"` | 0 | Absent upstream |
| `duration_param_type` | `git grep -i "class Duration"` | 0 | Absent upstream |
| `mutually_exclusive_option` | `git grep "mutually_exclusive"` | 0 | Absent upstream |
| `requires_option` | `git grep "requires=" src/` | 0 | Absent upstream |
| `command_aliases` | `git grep "aliases=" src/` | 0 | Absent upstream |
