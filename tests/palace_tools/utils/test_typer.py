"""Tests for the `palace.tools.utils.typer` helpers."""

import pytest
import typer

from palace.tools.utils import typer as typer_utils
from palace.tools.utils.typer import run_typer_app_as_main


class TestTyper:
    """Tests for the typer helper module."""

    @staticmethod
    def _single_command_app() -> typer.Typer:
        """Build an app with a single command, which typer does not wrap in a group."""
        app = typer.Typer()

        @app.command()
        def greet(name: str = "world") -> None:
            typer.echo(f"hello {name}")

        return app

    def test_version_option(
        self, capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch
    ) -> None:
        """The added `--version` option prints the package version."""
        monkeypatch.setattr(typer_utils, "__version__", "1.2.3")

        run_typer_app_as_main(
            self._single_command_app(),
            ["--version"],
            prog_name="test-app",
            standalone_mode=False,
        )

        assert capsys.readouterr().out.strip() == "1.2.3"

    def test_version_option_without_version(
        self, capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch
    ) -> None:
        """An unknown package version is reported as `unknown`."""
        monkeypatch.setattr(typer_utils, "__version__", None)

        run_typer_app_as_main(
            self._single_command_app(),
            ["--version"],
            prog_name="test-app",
            standalone_mode=False,
        )

        assert capsys.readouterr().out.strip() == "unknown"

    def test_command_still_runs(self, capsys: pytest.CaptureFixture[str]) -> None:
        """Adding `--version` leaves a single-command app invocable without a subcommand."""
        run_typer_app_as_main(
            self._single_command_app(),
            ["--name", "palace"],
            prog_name="test-app",
            standalone_mode=False,
        )

        assert capsys.readouterr().out.strip() == "hello palace"

    def test_uncaught_exception_is_reported(
        self, capsys: pytest.CaptureFixture[str]
    ) -> None:
        """An uncaught exception is printed to stderr rather than propagated."""
        app = typer.Typer()

        @app.command()
        def boom() -> None:
            raise ValueError("kaboom")

        assert (
            run_typer_app_as_main(
                app, [], prog_name="test-app", standalone_mode=False
            )
            is None
        )
        assert "kaboom" in capsys.readouterr().err
