import pytest
import click
from click.testing import CliRunner


def _make_cmd():
    @click.command()
    @click.option("--json-out", is_flag=True, mutually_exclusive=["yaml_out", "csv_out"])
    @click.option("--yaml-out", is_flag=True, default=False)
    @click.option("--csv-out", is_flag=True)
    def export(json_out, yaml_out, csv_out):
        click.echo(f"json={json_out},yaml={yaml_out},csv={csv_out}")

    return export


def test_mutually_exclusive_single_option_succeeds():
    runner = CliRunner()
    res = runner.invoke(_make_cmd(), ["--json-out"])
    assert res.exit_code == 0
    assert "json=True,yaml=False" in res.output


def test_mutually_exclusive_none_supplied_succeeds():
    runner = CliRunner()
    res = runner.invoke(_make_cmd(), [])
    assert res.exit_code == 0


def test_mutually_exclusive_conflict_raises_usage_error():
    runner = CliRunner()
    res = runner.invoke(_make_cmd(), ["--json-out", "--yaml-out"])
    assert res.exit_code == 2
    assert "mutually exclusive" in res.output.lower()


def test_mutually_exclusive_reverse_order_conflict():
    runner = CliRunner()
    res = runner.invoke(_make_cmd(), ["--csv-out", "--json-out"])
    assert res.exit_code == 2
    assert "mutually exclusive" in res.output.lower()


def test_mutually_exclusive_with_non_default_other_no_conflict():
    @click.command()
    @click.option("--a", is_flag=True, mutually_exclusive=["b"])
    @click.option("--b", default="fallback")
    def cmd(a, b):
        click.echo(f"{a}:{b}")

    runner = CliRunner()
    res = runner.invoke(cmd, ["--a"])
    assert res.exit_code == 0
    assert res.output.strip() == "True:fallback"


def test_mutually_exclusive_attribute_stored():
    opt = click.Option(["--a"], mutually_exclusive=["b", "c"])
    assert opt.mutually_exclusive == ("b", "c")
