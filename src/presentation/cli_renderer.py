from prompt_toolkit import prompt
from prompt_toolkit.completion import WordCompleter
from rich.console import Console
from rich.table import Table

from domain.observations import Observation


class ConsoleCli:
    def __init__(self) -> None:
        self._console = Console()

    def print_actions(self, actions: list[str]) -> None:
        self._console.print()
        self._console.rule(
            f"[bold cyan]Available actions ({len(actions)})",
            align="left",
            style="cyan",
        )

        if actions:
            for index, action in enumerate(actions, start=1):
                self._console.print(f"  [dim]{index:02}[/dim]  {action}")
        else:
            self._console.print("  [dim]No available actions[/dim]")

        self._console.print("\n[dim]Tab: autocomplete · exit: quit[/dim]")

    def render_prompt(self, actions: list[str]) -> str:
        completer = WordCompleter(actions + ["exit", "add_credentials"], sentence=True)
        return prompt(
            "> ",
            completer=completer,
            complete_while_typing=True,
        )

    def print_observation_table(
        self, observations: list[Observation], title: str | None
    ) -> None:

        table = Table(title=title)

        table.add_column("ID", style="cyan")
        table.add_column("Observed at", style="green")
        table.add_column("Command", style="yellow")
        table.add_column("Output", max_width=60, overflow="ellipsis", no_wrap=True)

        for observation in observations:
            table.add_row(
                str(observation.id),
                str(observation.observed_at),
                str(observation.command),
                str(observation.output).replace("\n", " "),
            )
        self._console.print(table)

    def print(self, string: str) -> None:
        self._console.print(string)
