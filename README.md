# Improvement of "The SPACE of AI: Real-World Lessons on AI's Impact on Developers" (Houck, Lowdermilk, Beyer, Clarke and Hanrahan)

arXiv 2508.00178, version 1, 31 July 2025. This is the version read and scored by the census. A magazine version of the same study by the same
five authors appeared in ACM Queue, volume 24, issue 2 (March 2026), DOI 10.1145/3807964. That version was not seen: its pages refused automated
access.

**What was improved, and how it was checked: see the report, [IMPROVEMENT-REPORT.md](IMPROVEMENT-REPORT.md).**

This repository holds one improvement made by the census of quantitative analyses of AI and the US economy: Python code, written from the paper
by the census project, that takes the survey export to the paper's main share (page 4: the share of developers who regularly use AI who say that
AI makes them more productive) and to the side share printed beside it. **It holds code and no result.** The survey answers are not public, so the
code has been run only on made-up exports, and no result was compared with the paper. **It has never run on the authors' data.**
Everything is in `improved/`. It holds none of the authors' materials and no data.

## Where to get the original materials

- **The paper**: https://arxiv.org/abs/2508.00178 (version 1). No code, data or questionnaire of the authors were found for it. Section 2 of the
  report lists the places searched.
- **The Queue version** (not seen): https://doi.org/10.1145/3807964.
- **The survey export** (Microsoft Forms, August 2024, 530 answers): held by the authors at Microsoft. It is not public, and the paper says nothing
  about access.

## Running

Python 3 with pandas and openpyxl. From `improved/`:

    python3 test/test_all.py       # made-up exports, checks, planted errors and the step check; under a minute

The command for a holder of the survey export is in `improved/README.md`.
