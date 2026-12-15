import json
from datetime import datetime
from pathlib import Path

from domain.observations import Observation


def save_logs(history: list[Observation]) -> str:
    directory = Path("saved_outputs")
    directory.mkdir(parents=True, exist_ok=True)
    filename = directory / f"history_{datetime.now():%Y%m%d_%H%M%S_%f}.json"
    data = [
        {
            "id": str(element.id),
            "observed_at": str(element.observed_at),
            "command": str(element.command),
            "output": str(element.output),
        }
        for element in history
    ]
    with filename.open("w", encoding="utf-8") as file:
        json.dump(data, file, indent=4, ensure_ascii=False)

    return str(filename)
