import pytest
import click
from click.testing import CliRunner


def test_bytesize_imports():
    assert hasattr(click, "ByteSize")
    assert hasattr(click, "BYTE_SIZE")
    assert isinstance(click.BYTE_SIZE, click.ByteSize)
    assert click.ByteSize().name == "bytesize"


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        (0, 0),
        (512, 512),
        ("0", 0),
        ("512", 512),
        ("10B", 10),
        ("10 b", 10),
        ("10KB", 10_000),
        ("1.5MB", 1_500_000),
        ("2GB", 2_000_000_000),
        ("1KiB", 1024),
        ("2.5MiB", int(2.5 * 1024**2)),
        ("2GiB", 2 * 1024**3),
        ("1tib", 1024**4),
        (" 100kb ", 100_000),
    ],
)
def test_bytesize_valid_inputs(raw, expected):
    param_type = click.ByteSize()
    assert param_type.convert(raw, None, None) == expected


@pytest.mark.parametrize(
    "bad_value",
    [
        "",
        "   ",
        "-10KB",
        -5,
        True,
        False,
        "10XB",
        "KB",
        "abc",
        "1.2.3MB",
    ],
)
def test_bytesize_invalid_inputs(bad_value):
    param_type = click.ByteSize()
    with pytest.raises(click.BadParameter):
        param_type.convert(bad_value, None, None)


def test_bytesize_cli_option():
    @click.command()
    @click.option("--limit", type=click.ByteSize(), required=True)
    def cmd(limit):
        click.echo(str(limit))

    runner = CliRunner()
    res = runner.invoke(cmd, ["--limit", "1.5MB"])
    assert res.exit_code == 0
    assert res.output.strip() == "1500000"

    bad = runner.invoke(cmd, ["--limit", "5XB"])
    assert bad.exit_code == 2
    assert "not a valid byte size" in bad.output
