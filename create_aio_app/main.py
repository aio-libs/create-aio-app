from functools import partial
from pathlib import Path

import click
import re
from typing import List
from typing import Optional
from typing import Tuple

from cookiecutter.exceptions import FailedHookException
from cookiecutter.exceptions import OutputDirExistsException
from cookiecutter.main import cookiecutter

from create_aio_app.utils.config import parse_arguments

parent = Path(__file__).parent

echo = partial(click.echo, err=True)


def _parse_target_comment(comment_line: str) -> str:
    return comment_line.split("|", 1)[0].strip()


def _get_make_commands(makefile_path: Path) -> List[Tuple[str, str]]:
    commands: List[Tuple[str, str]] = []
    last_comment: Optional[str] = None
    target_pattern = re.compile(r"^([a-zA-Z][a-zA-Z0-9\-_]*):")

    for line in makefile_path.read_text().splitlines():
        stripped_line = line.strip()
        if stripped_line.startswith("## "):
            last_comment = _parse_target_comment(stripped_line[3:])
            continue

        match = target_pattern.match(stripped_line)
        if match and last_comment:
            commands.append((match.group(1), last_comment))
        last_comment = None

    return commands


def show_commands(project_path: Path) -> None:
    makefile_path = project_path / "Makefile"
    if not makefile_path.exists():
        return

    commands = _get_make_commands(makefile_path)
    if not commands:
        return

    echo(click.style("\nAvailable make commands:\n", fg="bright_cyan"))
    for command, description in commands:
        echo(
            "{0} {1}".format(
                click.style(command.ljust(20), fg="bright_blue"),
                description,
            )
        )
    echo("")


def main():
    args = parse_arguments()
    template_path = str(parent / "template")

    kwargs = {}

    if args.get("name"):
        kwargs = {
            "no_input": True,
            "extra_context": {
                "project_name": args.get("name"),
                "use_postgres": "n" if args.get("without_postgres") else "y",
                "use_redis": "y" if args.get("redis") else "n",
                "use_uvloop": "y" if args.get("uvloop") else "n",
            },
        }

    try:
        result = cookiecutter(template_path, **kwargs)
    except (FailedHookException, OutputDirExistsException) as exc:
        if isinstance(exc, OutputDirExistsException):
            echo(
                click.style(
                    "\n\nDirectory with such name already exists!\n", fg="red")
            )
        return

    project_path = Path(result)
    folder = project_path.name

    echo(click.style("\n\nSuccessfully generated!\n", fg="bright_green",))
    echo("cd " + click.style(f"{folder}/", fg="bright_blue"))
    show_commands(project_path)
