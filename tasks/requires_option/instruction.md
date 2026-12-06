# Add `requires` Dependency Validation to `click.Option`

Extend `click.Option` (and `@click.option(...)`) to support a `requires` parameter declaring other option/parameter names that must be present whenever this option is supplied on the command line.

## Requirements

1. **Public API**:
   - Add `requires: cabc.Sequence[str] | None = None` to `click.Option.__init__`, stored on `self.requires: tuple[str, ...] = tuple(requires or ())`.
   - Ensure `@click.option(..., requires=[...])` forwards `requires` to `Option`.

2. **Validation Semantics**:
   - During `Command.parse_args(ctx, args)` (after all parameters have been parsed into `ctx.params` and `UNSET` values converted to `None`), check every `Option` with a non-empty `requires` sequence.
   - If `param.name` was supplied on the command line (`ctx.get_parameter_source(param.name) == ParameterSource.COMMANDLINE`), verify that every `req_name` in `param.requires` has a non-`None` value in `ctx.params` (and its source is not `None`).
   - If any required parameter is missing (`ctx.params.get(req_name) is None`), raise `click.UsageError` (with `ctx=ctx`) naming both the option and the missing required option(s).

3. **Edge Cases**:
   - If the option with `requires=[...]` is NOT passed on the command line, missing dependencies must NOT cause an error.
   - Required parameters satisfied via CLI flags, options, or defaults are accepted as long as `ctx.params.get(req_name) is not None`.
   - Works regardless of option order on the command line.
