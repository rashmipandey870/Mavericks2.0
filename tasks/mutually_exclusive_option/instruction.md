# Add `mutually_exclusive` Support to `click.Option`

Extend `click.Option` (and `@click.option(...)`) to support a `mutually_exclusive` parameter that prevents conflicting options from being supplied together on the command line.

## Requirements

1. **Public API**:
   - Add `mutually_exclusive: cabc.Sequence[str] | None = None` to `click.Option.__init__`, stored on `self.mutually_exclusive: tuple[str, ...] = tuple(mutually_exclusive or ())`.
   - Expose `"mutually_exclusive": list(self.mutually_exclusive)` in `Option.to_info_dict()` if desired, and ensure `@click.option(..., mutually_exclusive=[...])` forwards it to `Option`.

2. **Validation Semantics**:
   - During `Command.parse_args(ctx, args)` (after all parameters have been parsed into `ctx.params` and their `ParameterSource` recorded), check every `Option` with a non-empty `mutually_exclusive` sequence.
   - Only consider an option "supplied" if `ctx.get_parameter_source(param.name) == ParameterSource.COMMANDLINE`.
   - If an option `opt` was supplied on the command line AND any `other_name` in `opt.mutually_exclusive` was ALSO supplied on the command line (`ctx.get_parameter_source(other_name) == ParameterSource.COMMANDLINE`), raise `click.UsageError` (with `ctx=ctx`) stating that the options are mutually exclusive and cannot be used together.

3. **Edge Cases**:
   - Default values (even non-`None` defaults) or environment variables for the other option must NOT trigger a conflict if the other option was not passed on the command line.
   - Works regardless of the order in which the conflicting options appear on the command line.
