import argparse
from pathlib import Path

from routes import RoadManager, RoadRecord
from storage import SAMPLE_MAP, load_roads, save_roads

MENU = """
1. List roads
2. Add a road
3. Search by place
4. Update a road
5. Delete a road
6. Show summary
7. Find a route (Dijkstra)
8. Find a route (A*)
0. Exit"""


def show_roads(roads: list[RoadRecord], empty_message: str = "No roads yet.") -> None:
    if not roads:
        print(empty_message)
        return
    print(" ID  Road")
    for road in roads:
        status = "closed" if road.closed else "open"
        print(f"{road.id:>3}  {road.start} - {road.end}  |  {road.distance:g} km  |  {status}")


def read_road(old: RoadRecord | None = None) -> tuple[str, str, float, bool]:
    if old:
        print("Press Enter to keep a field unchanged.")
        start = input(f"From [{old.start}]: ").strip() or old.start
        end = input(f"To [{old.end}]: ").strip() or old.end
        distance = input(f"Distance in km [{old.distance:g}]: ").strip() or str(old.distance)
        default_status = "closed" if old.closed else "open"
    else:
        start = input("From: ")
        end = input("To: ")
        distance = input("Distance in km: ")
        default_status = "open"

    try:
        length = float(distance)
    except ValueError:
        raise ValueError("Enter a numeric distance in kilometers.") from None

    status = input(f"Status (open/closed) [{default_status}]: ").strip().lower() or default_status
    if status not in ("open", "closed"):
        raise ValueError("Enter open or closed.")
    return start, end, length, status == "closed"


def change_roads(manager: RoadManager, path: Path, choice: str) -> RoadManager:
    updated = RoadManager(manager.roads, manager.next_id)
    if choice == "2":
        road_id = updated.next_id
        updated.add(*read_road())
        message = f"Added road {road_id}."
    else:
        try:
            road_id = int(input("Road ID: "))
        except ValueError:
            raise ValueError("Enter a whole number for the road ID.") from None
        road = updated.get(road_id)
        if choice == "4":
            updated.update(road.id, *read_road(road))
            message = f"Updated road {road.id}."
        else:
            answer = input(f"Delete road {road.id} ({road.start} - {road.end})? [y/N]: ")
            if answer.strip().lower() not in ("y", "yes"):
                print("Deletion canceled.")
                return manager
            updated.delete(road.id)
            message = f"Deleted road {road.id}."

    save_roads(path, updated, previous=manager)
    print(message)
    return updated


def show_route(manager: RoadManager, use_astar: bool) -> None:
    start = input("Start: ")
    end = input("Destination: ")
    result = manager.shortest_route(start, end, use_astar)
    if result.path:
        print(f"{' -> '.join(result.path)} ({result.distance:g} km)")
    else:
        print("No open route connects those places.")


def main() -> int:
    parser = argparse.ArgumentParser(description="Manage roads and find routes.")
    parser.add_argument("--data", type=Path, help="open a JSON file, or start an empty one at this path")
    custom_file = parser.parse_args().data
    path = custom_file or Path("roads.json")
    print("Route Finder")
    try:
        if custom_file is None and not path.exists() and SAMPLE_MAP.is_file():
            manager = load_roads(SAMPLE_MAP)
            print(f"Loaded {len(manager.roads)} sample roads. Changes will be saved to {path}.")
        else:
            manager = load_roads(path)
            print(f"Data file: {path}")
    except (OSError, ValueError) as error:
        print(error)
        return 1

    while True:
        print(MENU)
        try:
            choice = input("Choose: ").strip()
            if choice == "0":
                return 0
            if choice == "1":
                show_roads(manager.roads)
            elif choice == "3":
                query = input("Place name: ")
                show_roads(manager.search(query), "No matching roads.")
            elif choice == "6":
                opened, closed, distance = manager.summary()
                print(f"Open roads: {opened} | Closed roads: {closed} | Open road distance: {distance:g} km")
            elif choice in ("7", "8"):
                show_route(manager, use_astar=choice == "8")
            elif choice in ("2", "4", "5"):
                manager = change_roads(manager, path, choice)
            else:
                print("Choose one of the menu numbers.")
        except ValueError as error:
            print(error)
        except OSError as error:
            print(f"Could not save changes. {error}")
        except (EOFError, KeyboardInterrupt):
            print()
            return 0


if __name__ == "__main__":
    raise SystemExit(main())
