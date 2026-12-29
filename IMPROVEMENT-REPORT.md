# Improvement report: code from the paper for the share of developers who say AI makes them more productive

| | |
|---|---|
| Study | The SPACE of AI: Real-World Lessons on AI's Impact on Developers |
| Authors | Houck, Lowdermilk, Beyer, Clarke and Hanrahan, 2025 |
| Version used | arXiv 2508.00178, version 1 (31 July 2025), https://arxiv.org/abs/2508.00178 |
| Census score before | 3 of 7: method described: a survey stated as the one step, with the answers that count as agreement, the number of people behind the share and any weighting unprinted; survey answers not published |
| Census score after | 4 of 7: code of ours, written from the paper, runs from a survey export to the main share; mark "our code, never run on the authors' data" |
| Date | 29 December 2026 |
| Done by | Claude Opus 5.5, under the census project's improvement protocol |
| Cost | 4.02 dollars at API list prices: 1.79 for the searches, the code and its checks and 2.23 for the second check and this repository |

## 1. Summary
The paper reports that 90 percent of developers who regularly use AI say that it makes them more productive (page 4), from a survey of 530 developers in August 2024, but the authors published neither the answers nor any code. This improvement adds Python code, written from the paper's description of the survey, that takes the survey export to that share and to the side number printed beside it (80 percent would be sad if they could no longer use AI). The code has run only on made-up exports shaped like the survey, so the new score says that the counting step is now written down and tested, not that the number was reproduced.

## 2. What the authors published
The paper only. It describes the survey on pages 2 and 3: Microsoft Forms, August 2024, 3,500 people invited, 530 answers (15 percent), over 80 percent from Microsoft and developers from at least 15 other companies, recruited through professional networks, with the company name optional. The Microsoft sample was drawn at random from developers in the United States who are individual contributors, with some groups left out. Answers were anonymous. The paper prints the regular-use question (Figure 1), the productivity statement on a 5-point scale (under Figures 4 and 5) and the shares, but not the full questionnaire, the number of people behind the 90 percent, or which answers count as agreement.
Searched on 29 December 2026: GitHub repositories (two queries): nothing. DataCite (covers Harvard Dataverse, openICPSR, Zenodo, Dryad, Mendeley Data and figshare): nothing. The arXiv record: version 1 only, no ancillary files. The Microsoft Research page of the paper: a link to arXiv only. Zenodo's own search: server error. OpenAlex: a magazine version of the same study, ACM Queue volume 24, issue 2 (March 2026), DOI 10.1145/3807964, by the same five authors; its pages refuse automated access and were not opened. Searched on 24 and 25 December 2026 for the census score: the pages of the authors and of their lab, summaries by others, slides by one author, web searches: nothing. OSF and Harvard Dataverse's own search refuse automated access and were not searched.

## 3. What was improved
`improved/code/run_all.py` reads one or more Microsoft Forms exports (.xlsx as Forms gives them, or .csv), one row per answer, each file labelled Microsoft or outside in the settings. It keeps every submitted row and stops on a repeated ID. It codes the five text answers of the agreement scale, takes as the base the developers who answered Yes to the regular-use question of Figure 1 and gave an answer to the productivity statement, counts Agree and Strongly agree, and pools the two samples without weights. It writes the share, its count and base, the same by sample, and the side number built the same way.
The wording of the questions is the authors' and is not typed into the code: the column names are settings, and the made-up exports use short headers of our own. `improved/code/settings.json` holds every open choice with its place in the paper. `improved/test/` holds a generator of made-up exports, the tests, the planted errors, and a check of one step on values the paper prints.

## 4. How it was checked
- The generator writes two made-up exports with the layout of a Forms export and the size the paper describes: 530 rows, about 430 from Microsoft and 100 from outside, the Forms columns in Forms order, text answers, blanks where a question was skipped, non-users branched past the AI questions in the Microsoft form, a few non-users who answered them anyway in the outside form, a usage-frequency question with the four groups of Figure 4, an optional company field with spelling variants, a few blank answers to the regular-use question, and a few answers with a trailing space. The answers are random, not the paper's values. The generator records the true counts and shares by its own path, without reading the exports.
- 72 checks on four made-up surveys (one of them as .csv): rows, rows by sample, Yes answers, base, agreement count and share for the main and the side item, overall and by sample. All pass.
- 12 planted errors, each must fail: the base taken as all rows, neutral counted as agreement, the top answer only, the scale read in reverse, the Microsoft file only, the mean of the two samples' shares, the outside sample weighted to half the total, the base taken as anyone who answered, blanks kept in the base, agreement counted outside the base, answers not stripped of spaces, any answer but No counted as a regular user. All 12 are caught.
- A check of one step on printed values (in `improved/test/` only): Figure 2 (page 5) prints the neutral, Agree and Strongly agree segments for five items, and the text of page 5 gives the share that "agree or strongly agree". Agree plus Strongly agree gives the text's number for four of the five items, within rounding of the printed segments. For customer value, the printed numbers do not agree. Counting the top answer only, or neutral too, is off by 48 points or more. This supports reading "agree" as the top two answers. It checks that reading, not our number.
- A run from a clean copy in a new folder gives byte-identical output files.
- A second check by a new agent wrote its own version of the counting step from the paper and the frozen choices, before reading this code, and got the same counts and shares on two made-up surveys. Its two planted errors (the base cut to users who answered the frequency question of Figure 4, and a Figure 2 item in place of the productivity statement) were caught. A third (any answer but No counted as a regular user) was not caught at first, because the made-up exports never left the regular-use question blank; the generator now leaves a few blank, and that error is caught. The main computation did not change.

## 5. What it does not do
It does not reproduce the 90 percent: the answers are not public, and the code has never run on them. It cannot tell how many developers stand behind the 90 percent: 75 percent of 530 is about 398 Yes answers (Figure 1), while the four frequency groups of Figure 4 add to 380, and the paper prints neither as the base. The item behind the 90 percent is our reading: no single item of Figure 2 gives 90 (the closest gives 88), but an item that the paper does not print, as the item behind the 80 percent is not printed, cannot be ruled out. It does not rebuild the interviews or the observation study, or the other figures of the paper. It does not check whether the Queue version prints different numbers.

## 6. Choices the paper does not state
- The item: the productivity statement named under Figures 4 and 5 is taken as the item behind the 90 percent; the paper does not say so in words.
- Agreement: Agree or Strongly agree, the paper's own usage on page 5 and in Figure 5.
- Base: Yes to the regular-use question and an answer to the item; blanks leave the base. Anyone who answered the item is a switch.
- Pooling: Microsoft and outside developers in one share, as the caption names no sample. Each sample alone is a switch.
- Weights: none; the paper names none.
- Rows: every submitted row; answers are anonymous, so no repeat can be removed.
Details, with the place in the paper of each: `improved/out/choices.tsv`.

## 7. How to get the data
The survey export is held by the authors at Microsoft. It is not public, and the paper says nothing about access. A holder of the export puts the files in one folder, sets the file names, sample labels and column headers in `improved/code/settings.json`, and runs the command below. The repository holds no data.

## 8. How to run it
Python 3.11 with pandas 2.2 and openpyxl 3.1. From the folder `improved/`:
- On an export: `python3 code/run_all.py <folder with the export files>` (writes `out/result.json` and `out/summary.txt`).
- The tests: `python3 test/test_all.py` (writes `out/checks.txt`, `out/planted.txt`, `out/printed-step-check.txt`).
- A made-up export: `python3 test/make_fake.py <folder> <seed>`.

## 9. Files
- `README.md`: what this repository is and where to get the original materials.
- `improved/code/`: `run_all.py` and `settings.json`.
- `improved/test/`: `make_fake.py` (made-up exports), `test_all.py` (checks, planted errors, step check), `printed_figure2.tsv` (values typed from Figure 2 and the text of page 5, used only in the step check).
- `improved/out/`: `checks.txt` and `planted.txt` (on made-up exports), `printed-step-check.txt` (on values the paper prints), `choices.tsv`.
- `improved/inputs/SOURCES.tsv`: the inputs and where they are held.
- `improved/README.md`: what the code does and how to run it.
