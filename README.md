# From Embarrassment to Re-engagement: A Multimodal Analysis of Behavioural Displays and Interpersonal Responses in Scripted Social Interactions


**APEC-URP · KAIST · Preliminary research**

[View the research website and explore four annotated cases](https://akhryss22.github.io/interaction-recovery/)

*Friends*, Season 5, Episodes 11 and 12

How do visible and vocal cues unfold around a public difficulty, who responds, and when do the original partners resume their activity?

**Pilot evidence.** Nine of 16 first display intervals included both visual and audible cues from the target. Only five had positive temporal overlap. We selected these incidents partly from behavioural cues and have no matched routine turns. These observations motivated three prospective tests.

1. **H1.** Compare the occurrence of both channels after public difficulties and in matched routine turns selected independently of the cues.
2. **H2.** Compare joint returns following supportive and clearly non-supportive first replies by the original partner. Record requests to continue before viewing the outcome. The earlier practical-offer versus reassurance-only comparison remains exploratory because the eligible counts were one and zero.
3. **H3.** Test whether adding temporal features improves balanced accuracy over otherwise identical static inputs on unseen episodes. Evaluate score smoothing separately.

[Case review](data/annotations/Case%20review.csv) · [Behavioural codebook](data/annotations/Codebook.csv)

## From an interaction to a result

1. **Identify the original pair.** Mark the public mishap and the shared activity in [BORIS](data/annotations/Reviewed.boris).
2. **Describe the display.** Use the [codebook](data/annotations/Codebook.csv) to mark smiles, head dips, hesitations and other observable cues. Retain competing explanations.
3. **Identify the first response.** Record who responded and when. Across 16 candidates, eight reactions began after the display and one overlapped it. Five timings were uncertain and two were missing. The only clear overlap involved a third person.
4. **Check for a joint return.** Require a later task contribution by both partners. In case E11_007, Phoebe offers Joey a guitar. Their subsequent question and answer about a chord establish a separate exchange about the lesson. Counting the offer itself as success would bias the comparison.

The [234 behavioural records](data/annotations/Events.csv) include multiple actions per case. Behavioural phases follow the action without fixed time limits.

## Reproduce the pilot results

[Open the pilot analysis in Google Colab](https://colab.research.google.com/github/akhryss22/interaction-recovery/blob/main/notebooks/pilot_analysis.ipynb) or [inspect the notebook](notebooks/pilot_analysis.ipynb). Run all cells on CPU to reproduce cue combinations, the timing table, threshold comparison and consecutive alerts from the public CSV files. The notebook evaluates saved predictions. For model fitting, use the full notebook linked below.

## Posture classification

The separate ML task predicts whether a visible head inclines toward the chest. Each model trained on one episode and was evaluated on the other. Balanced accuracy averages sensitivity and specificity.

| Test episode | Eligible poses | Previous logistic model | Boosted trees | Tree precision | Tree recall |
| --- | ---: | ---: | ---: | ---: | ---: |
| 11 | 29,130 | 79.69% | 79.83% | 51.20% | 82.29% |
| 12 | 30,116 | 77.71% | 80.63% | 58.23% | 72.78% |

The trees found 270 additional downward poses with 218 fewer false alerts in Episode 12. Episode 11 gained 78 detections at the cost of 206 additional false alerts. See [the full comparison](results/results.json) for all seven configurations.

**Interpretation.** Posture flags guide footage review. They cannot establish embarrassment. All 63,950 source frames were processed computationally. Most reference labels came from consecutive 32 × 32 crops. [Native-scale checks of 51 disputed poses](data/annotations/Decisions.csv) retained 19 down, 29 level or up and three unclear. Independent student coding remains pending. Both episodes informed model selection, so performance on a new episode is still unknown.

## Reproduce the analysis

Use Python 3.12. The pipeline starts from stored MediaPipe measurements, image features and visual ratings. The raw episodes are excluded. For a notebook workflow, download [posture.ipynb](notebooks/posture.ipynb) and open it in Colab. It contains the inputs and can be run on CPU. The notebook is large and may exceed GitHub’s preview limit.

```sh
python -m venv .venv
# Windows PowerShell
.venv\Scripts\Activate.ps1
# macOS or Linux instead
# source .venv/bin/activate

python -m pip install -r requirements.txt
python tests/test_study.py
python run.py
python tests/test_study.py --rebuilt
```

The first check uses the archived results. The second checks the rebuilt tables and compares the metrics with the archive. The reference run used Windows and Python 3.12. Numerical differences across platforms can affect the strict comparison.

## Repository guide

| Location | Contents |
| --- | --- |
| [data/annotations](data/annotations/) | BORIS project, coding rules, events, timing and review decisions |
| [data/features](data/features/) | Saved landmarks, image descriptors and label reconstruction inputs |
| [src](src/) | Adjacent-frame matching, feature construction and model comparison |
| [results](results/) | Reference metrics, individual pose labels and frame timelines |
| [Data guide](DATA.md) | File keys, units, exclusions and instructions for relinking footage |

The project is preliminary research. The [interactive gallery](https://akhryss22.github.io/interaction-recovery/#study) pairs short video excerpts with the annotation timelines. Choose a frame to compare the original image, BORIS events and pose scores. The research documents remain private. Access to the repository does not grant rights to distribute the source episodes.
