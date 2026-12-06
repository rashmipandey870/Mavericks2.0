# Add Subcommand `aliases` Support to `click.Command` and `click.Group`

Extend `click.Command` and `click.Group` so subcommands can be registered with aliases, invoked by any alias, and displayed with their aliases in group `--help` output.

## Requirements

1. **Public API**:
   - Add `aliases: cabc.Sequence[str] | None = None` to `click.Command.__init__`, stored as `self.aliases: tuple[str, ...] = tuple(aliases or ())`.
   - Update `Group.add_command(self, cmd: Command, name: str | None = None, *, aliases: cabc.Sequence[str] | None = None) -> None` to accept optional `aliases` (falling back to `cmd.aliases` if `aliases is None`).
   - `@group.command(aliases=[...])` works seamlessly because `@group.command` forwards keyword arguments to `Command` and `add_command`.

2. **Command Resolution & Collision Detection**:
   - Maintain an alias mapping (e.g. `self._aliases: dict[str, str] = {}`) on `Group` mapping each alias to the canonical command name.
   - In `Group.add_command`: if the primary `name` or any alias collides with an already-registered command name or alias on the group, raise `ValueError`.
   - In `Group.get_command(self, ctx, cmd_name)`: look up `cmd_name` in `self.commands`; if not found, resolve via `self._aliases.get(cmd_name)` and return `self.commands.get(canonical)`.

3. **Help Rendering**:
   - In `Group.format_commands(self, ctx, formatter)`: for each visible command, if it has aliases (from `cmd.aliases` or registered aliases), format its left column as `f"{subcommand} ({', '.join(aliases)})"` (e.g. `status (st, stat)`), and compute `limit` using the formatted label width.
