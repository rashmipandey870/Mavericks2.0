from datetime import timedelta
import pytest
import click
from click.testing import CliRunner


def test_duration_imports():
    assert hasattr(click, "Duration")
    assert hasattr(click, "DURATION")
    assert isinstance(click.DURATION, click.Duration)
    assert click.Duration().name == "duration"


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        (0, timedelta(0)),
        (30, timedelta(seconds=30)),
        (1.5, timedelta(seconds=1.5)),
        (timedelta(minutes=5), timedelta(minutes=5)),
        ("45", timedelta(seconds=45)),
        ("45s", timedelta(seconds=45)),
        ("500ms", timedelta(milliseconds=500)),
        ("1h30m", timedelta(hours=1, minutes=30)),
        ("1.5h", timedelta(hours=1.5)),
        ("2d", timedelta(days=2)),
        ("1w2d3h4m5s", timedelta(weeks=1, days=2, hours=3, minutes=4, seconds=5)),
        (" 2H 15M ", timedelta(hours=2, minutes=15)),
    ],
)
def test_duration_valid_inputs(raw, expected):
    assert click.Duration().convert(raw, None, None) == expected


@pytest.mark.parametrize(
    "bad_value",
    [
        "",
        "   ",
        "-5m",
        -10,
        timedelta(seconds=-1),
        True,
        False,
        "10x",
        "1h30",
        "abc",
    ],
)
def test_duration_invalid_inputs(bad_value):
    with pytest.raises(click.BadParameter):
        click.Duration().convert(bad_value, None, None)


def test_duration_cli_option():
    @click.command()
    @click.option("--timeout", type=click.Duration(), required=True)
    def cmd(timeout):
        click.echo(str(int(timeout.total_seconds())))

    runner = CliRunner()
    res = runner.invoke(cmd, ["--timeout", "1h30m"])
    assert res.exit_code == 0
    assert res.output.strip() == "5400"

    bad = runner.invoke(cmd, ["--timeout", "10y"])
    assert bad.exit_code == 2
    assert "not a valid duration" in bad.output
