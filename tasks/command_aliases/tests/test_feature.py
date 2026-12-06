import pytest
import click
from click.testing import CliRunner


def _make_group():
    @click.group()
    def cli():
        pass

    @cli.command(aliases=["st", "stat"])
    def status():
        """Show current status."""
        click.echo("status ok")

    @cli.command()
    def version():
        """Show version."""
        click.echo("1.0")

    return cli


def test_alias_invocation_primary_and_aliases():
    cli = _make_group()
    runner = CliRunner()
    for name in ["status", "st", "stat"]:
        res = runner.invoke(cli, [name])
        assert res.exit_code == 0
        assert res.output.strip() == "status ok"


def test_alias_shown_in_help():
    cli = _make_group()
    runner = CliRunner()
    res = runner.invoke(cli, ["--help"])
    assert res.exit_code == 0
    assert "status (st, stat)" in res.output


def test_add_command_with_explicit_aliases():
    @click.group()
    def cli():
        pass

    @click.command()
    def build():
        click.echo("building")

    cli.add_command(build, aliases=["b"])
    runner = CliRunner()
    res = runner.invoke(cli, ["b"])
    assert res.exit_code == 0
    assert res.output.strip() == "building"


def test_alias_collision_raises_value_error():
    @click.group()
    def cli():
        pass

    @cli.command(aliases=["s"])
    def status():
        pass

    with pytest.raises(ValueError):
        @cli.command(aliases=["s"])
        def sync():
            pass


def test_unknown_alias_fails():
    cli = _make_group()
    runner = CliRunner()
    res = runner.invoke(cli, ["unknown"])
    assert res.exit_code == 2
