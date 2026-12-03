import json
import os
from pathlib import Path
from tempfile import NamedTemporaryFile

from routes import RoadManager, RoadRecord

SAMPLE_MAP = Path(__file__).resolve().parent / "data" / "sample_map.json"


def load_roads(path: Path) -> RoadManager:
    try:
        with path.open(encoding="utf-8") as file:
            data = json.load(file)
        if not isinstance(data, dict) or not isinstance(data.get("roads"), list):
            raise ValueError("Expected a list of roads.")
        roads = [RoadRecord(row["id"], row["from"], row["to"], row["distance"], row["closed"])
                 for row in data["roads"]]
        return RoadManager(roads, data["next_id"])
    except FileNotFoundError:
        return RoadManager()
    except (KeyError, TypeError, ValueError, OverflowError, RecursionError) as error:
        raise ValueError(f"Invalid road data in {path}. The original file was preserved.") from error


def save_roads(path: Path, manager: RoadManager, previous: RoadManager | None = None) -> None:
    data = {
        "next_id": manager.next_id,
        "roads": [
            {"id": road.id, "from": road.start, "to": road.end,
             "distance": road.distance, "closed": road.closed}
            for road in manager.roads
        ],
    }
    temporary = None
    try:
        with NamedTemporaryFile(mode="w", encoding="utf-8", dir=path.parent, delete=False) as file:
            temporary = Path(file.name)
            json.dump(data, file, indent=2, ensure_ascii=False, allow_nan=False)
            file.write("\n")
        if path.exists():
            current = load_roads(path)
            if previous is not None and (current.next_id != previous.next_id or current.roads != previous.roads):
                raise ValueError(f"{path} changed since you opened it. Restart to load the latest records.")
        os.replace(temporary, path)
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)
