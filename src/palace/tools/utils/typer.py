#
# Helpers for the `typer` package.
#
import sys
import traceback
from typing import Annotated, Any

import typer

from palace.tools import __version__


def _version_callback(
    ctx: typer.Context, param: typer.CallbackParam, value: bool
) -> None:
    if not value or ctx.resilient_parsing:
        return
    typer.echo(__version__ if __version__ is not None else "unknown")
    ctx.exit()


def _version_option() -> Any:
    """Build the eager ``--version`` option as a command parameter.

    As of typer 0.29, typer no longer depends on `click`: it vendors its own
    private fork, so a `click.Option` is not a parameter typer can consume.
    We therefore let typer build the parameter for us, from a throwaway app
    that declares nothing but the option we want, and pluck it back out.

    :return: The parameter object typer built for ``--version``, ready to be
        appended to the parameters of a command built by ``get_command``.
    """
    option_app = typer.Typer()

    @option_app.command()
    def _option_holder(
        version: Annotated[
            bool,
            typer.Option(
                "--version",
                is_eager=True,
                expose_value=False,
                callback=_version_callback,
                help="Show the version and exit.",
            ),
        ] = False,
    ) -> None: ...

    params = typer.main.get_command(option_app).params
    return next(param for param in params if "--version" in param.opts)


def run_typer_app_as_main(app: typer.Typer, *args: Any, **kwargs: Any) -> Any | None:
    """Run a typer app as the main function.

    Adds a global ``--version`` option to the app and catches any uncaught
    exceptions, printing them to stderr.
    """
    cmd = typer.main.get_command(app)
    cmd.params.append(_version_option())
    try:
        return cmd(*args, **kwargs)
    except typer.Exit as e:
        sys.exit(e.exit_code)
    except Exception:
        traceback.print_exc()

    return None
