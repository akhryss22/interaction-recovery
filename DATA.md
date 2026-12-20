# Data guide

## Inspect a case

Open `data/annotations/Reviewed.boris` in BORIS. Relink the two files by basename to your own copies of the 720p episodes. The website includes selected clips with audio and still images under docs/excerpts. Full episodes and local absolute paths remain outside the repository. If your edition has a different lead-in, verify the clock before interpreting an event.

Filter `Events.csv` to a case ID such as E12_005. Each row describes a point event or a state interval. Start and stop are seconds on the source clock. Point events have no stop. The 20 display intervals collapse to 16 candidates because some actions continue across edits.

In `Timing.csv`, subtract first_stop from reaction. A negative delta indicates possible overlap. Check `Case review.csv` before assigning a reaction to the original partner. In E12_005, 927.114 − 927.907 = −0.793 seconds. Monica intervened while Chandler was speaking, but Doug was the original partner. A camera cut or an existing smile can also obscure the onset.

## Follow a pose through the pipeline

- The landmark inputs use zero-based frame0 and a relative clock. The tracker adds 105 ms to align the two source files. Output frames are one-based. Pose indexes are zero-based within a frame.
- `src/episodes_ml.py` reconstructs tracks and an earlier screening model. Its printed confusion counts refer to the legacy sample only. Use the final results from `src/compare.py` for the reported comparison.
- `blocks*.npy` and `hog*.npy` contain ordered appearance descriptors for scored poses. Their order must match the eligibility screen. Raw landmark measurements came from 640 × 360 inputs. The later edge descriptors use source crops resized to 64 × 64.
- `index*.csv` maps sheet positions to frame and pose. A negative input_row means a frame without a detected pose. In `ranges.txt`, each inclusive endpoint equals 100 × row + column. Downward runs precede the vertical bar and unclear runs follow it. Other detected views default to level or up.
- `reviews.csv` holds the earlier sampled ratings. `Decisions.csv` applies the subsequent review of 51 disagreements. The three unresolved views are excluded from supervised scoring.
- Join `labels11.csv` or `labels12.csv` by episode, frame and pose. Track IDs are temporary. The before field stores the consecutive rating, visual stores the revised reference and down stores the model flag. Values 1, 0 and ? mean downward, level or up, and unclear. A blank model flag means no score. The probability field is an uncalibrated score.
- `timeline*.csv` contains a row for every source frame. The down column counts positive model flags. A frame can contain several poses. The difference between 70,386 scored poses and 59,246 evaluated poses reflects uncertain references.

## Read the model comparison

The prior and corrected models use logistic regression with the old and revised training labels. Native uses alternate edge descriptors. Temporal smooths the corrected model. Combined averages the two logistic scores before smoothing. Tree uses histogram gradient boosting with both image representations. Ensemble blends tree and corrected logistic scores. Smoothing uses up to four preceding and four following positions within a continuous track, so these are offline estimates.

In `results.json`, BA, recall, precision and F1 are percentages. The fields tn, fp, fn and tp are counts. Unchanged_BA excludes observations where the earlier and revised references differ. The archived labels and timelines use the tree configuration. New runs write to the ignored outputs directory.
