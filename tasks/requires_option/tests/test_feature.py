import pytest
import click
from click.testing import CliRunner


def _make_cmd():
    @click.command()
    @click.option("--user", default=None)
    @click.option("--host", default=None)
    @click.option("--deploy", is_flag=True, requires=["user", "host"])
    def cli(user, host, deploy):
        click.echo(f"deploy={deploy},user={user},host={host}")

    return cli


def test_requires_not_triggered_when_option_absent():
    runner = CliRunner()
    res = runner.invoke(_make_cmd(), [])
    assert res.exit_code == 0
    assert "deploy=False" in res.output


def test_requires_succeeds_when_all_present():
    runner = CliRunner()
    res = runner.invoke(_make_cmd(), ["--deploy", "--user", "alice", "--host", "prod"])
    assert res.exit_code == 0
    assert "deploy=True,user=alice,host=prod" in res.output


def test_requires_succeeds_in_reverse_order():
    runner = CliRunner()
    res = runner.invoke(_make_cmd(), ["--host", "prod", "--user", "alice", "--deploy"])
    assert res.exit_code == 0


def test_requires_fails_when_missing_one():
    runner = CliRunner()
    res = runner.invoke(_make_cmd(), ["--deploy", "--user", "alice"])
    assert res.exit_code == 2
    assert "requires" in res.output.lower()
    assert "host" in res.output


def test_requires_fails_when_missing_all():
    runner = CliRunner()
    res = runner.invoke(_make_cmd(), ["--deploy"])
    assert res.exit_code == 2
    assert "user" in res.output


def test_requires_attribute_stored():
    opt = click.Option(["--deploy"], requires=["user", "host"])
    assert opt.requires == ("user", "host")
