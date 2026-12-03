# Route Finder testing

Run `python3 -m unittest -v` in the project folder. The tests use temporary files. Menu and restart checks launch the app in a new Python process.

| Input or action | Expected result | Actual result | Pass/fail |
|---|---|---|---|
| Open a missing practice file. List roads and show the summary. | Menu opens with zero roads. | Displayed “No roads yet.” and totals of 0 open, 0 closed, and 0 km. | Pass |
| Add Home–Park at 2.5 km with the default status. | Assign an ID and save an open road. | Assigned ID 1. The next run listed the open road at 2.5 km. | Pass |
| Enter a blank start, a negative distance, or a word for distance. | Reject each invalid road and preserve the existing record. | Displayed a field-specific message each time. The saved file remained byte-for-byte identical. | Pass |
| Search for `pAr`, then `Museum`, after adding Home–Park. | Match part of Park regardless of case and report an empty Museum search. | Found Home–Park, then displayed “No matching roads.” | Pass |
| Enter a menu choice of 9, a road ID of `abc`, and an unknown ID of 99. | Explain each input and return to the menu. | Prompted for a menu number and a whole-number ID, reported unknown ID 99, and accepted the next command. | Pass |
| Update road 1 to 3.5 km and closed, keep its endpoints, exit, and restart. | Save the changed fields under the same ID. | The new process listed ID 1, Home–Park, 3.5 km, closed. | Pass |
| Delete road 1, first pressing Enter, then confirming with `yes`. Restart and add another road. | Cancel the first deletion, save the second, and issue a fresh ID. | The first attempt kept road 1. After confirmation the list reopened empty. The next road received ID 2. | Pass |
| Enter open Home–School at 3.5 km, open School–Park at 2 km, and closed Home–Park at 8 km. | Count 2 open and 1 closed. Open distance is 3.5 + 2 = 5.5 km. | Reported 2 open, 1 closed, and 5.5 km. Both searches routed via School for 5.5 km. | Pass |
| On the sample map, find Home–Airport, close Library–Hospital (ID 6), and restart. | Use the 13.1 km route first and the 13.3 km detour after the closure. | Both searches went via Library first, then via Mall after restart. The sample file kept its original bytes. | Pass |
| Close the only road between two places. Also try the same start and end, and an unknown place. | Report disconnection, a 0 km trip, and an unknown endpoint. | Both algorithms produced all three expected results. | Pass |
| Open truncated JSON, invalid UTF-8, or JSON with an invalid road list or next ID. | Report damaged data and preserve the file. | Each run reported the error and preserved the original bytes. | Pass |
| Open an earlier save containing road 12 and next ID 25. | Use the saved records and ID sequence. | Listed road 12 and saved the next road as 25. | Pass |
| Add a road with the working file set inside a missing folder. | Report the save error and keep the current list intact. | Displayed “Could not save changes.” The list stayed empty. | Pass |
| Edit a working file from a second session, then attempt to save an older copy. Repeat with damaged JSON on disk. | Preserve the newer file in both cases. | The save reported the change or damage and left the bytes intact. | Pass |
