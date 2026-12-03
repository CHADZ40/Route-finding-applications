# Route Finder

**Team08 · COSC 221 · Route Finding**

Find the shortest trip between two places in a fictional town. Each road has an ID, two endpoints, a distance in kilometers, and an open or closed status. Closing a road takes it out of route searches until you reopen it.

## Run the app

Open a terminal in the project folder, or in the folder where you extracted the ZIP. Use Python 3.10 or newer. Everything runs with the Python standard library.

```sh
python3 main.py
```

On Windows, you can use `py main.py`. Enter a menu number and press Enter. The first run opens the 17 sample roads. The first successful edit creates `roads.json` in the current folder. Later edits save immediately, and the same command reopens your work. To practice with an empty list, run `python3 main.py --data practice.json` with a new filename.

## Try it in class

Use a freshly extracted copy for this 5–7 minute walkthrough.

1. Choose **7**. Enter `Home` and `Airport`. The shortest trip is Home → School → Library → Hospital → Airport, **13.1 km**.
2. Choose **2**. Add a road from `Home` to `Airport`, enter `5` km, and press Enter to accept `open`. Choose **3** and search for `airport` to see the new road, ID **18**. Choose **8** to run A* between the same places. The direct trip is **5 km**.
3. Choose **4** and enter ID `18`. Press Enter for the two endpoints and distance, then enter `closed`. Choose **6** to see **17 open roads, 1 closed road, and 62 km of open roads**. Choose **7** again for Home to Airport. The trip returns to **13.1 km**.
4. Choose **0**, restart, and choose **1**. Road 18 still shows as closed. Choose **5** and enter `18`. Press Enter to cancel. Repeat and enter `yes` to delete it.

## How the code works

| File | What it does |
|---|---|
| `main.py` | Displays the menu, reads input, confirms deletions, and shows results. |
| `routes.py` | Defines `RoadRecord` and `RoadManager`. The manager keeps roads in a dictionary keyed by ID so edits and deletions can look up the exact road. |
| `storage.py` | Loads JSON and saves each edit. It finishes writing a temporary file before replacing the working copy. If the saved data is damaged, it reports the problem and preserves the file. |
| `data/sample_map.json` | Holds the 17 fictional roads used on the first run. |
| `test_routes.py` and `TESTING.md` | The menu tests and their observed results. Run `python3 -m unittest -v` to repeat them. |

For a route search, the manager connects places that share an open road. Dijkstra explores the shortest distance traveled so far. A* adds a lower bound on the distance still to travel. It counts the fewest roads left to reach the destination and multiplies by the length of the shortest open road. On the sample trip to Airport, the estimate from School is two roads × 2.5 km = 5 km. Adding the 2.7 km already traveled gives School a priority of 7.7 km. Both searches work with newly entered places.

## Team contributions

| Member | Contribution documented in the group project |
|---|---|
| Tith Thearaseth | Graph representation and loading the sample map |
| Heng Raboth | Road closures and finding detours |
| Sokhom Menghour (representative) | Dijkstra's shortest-path algorithm |
| Lim Sokheang | A* search and the original algorithm comparison |
| Soth Seihaknoreak | Command-line interface and the original map visualization |

## Known limitations

Roads run in both directions, with one road per pair of places. Trips use the distances entered by the group. Removing the last road that mentions a place also removes it from route searches. The JSON file is intended for one editor at a time.
