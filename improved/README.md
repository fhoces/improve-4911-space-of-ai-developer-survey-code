# Code for the main share of page 4, written from the paper

The study is "The SPACE of AI: Real-World Lessons on AI's Impact on Developers" (Houck, Lowdermilk, Beyer, Clarke and Hanrahan, arXiv 2508.00178,
version 1, 2025). The code goes from the survey's Microsoft Forms export to the share of developers who regularly use AI who agree that AI makes
them more productive, and to the side share built the same way. **It has never been run on the authors' data. It has no result.** What was done and
checked: [the report](../IMPROVEMENT-REPORT.md).

## The step
`code/run_all.py` reads one or more export files (.xlsx or .csv), each labelled as a sample in the settings, and stops on a repeated ID. It codes the
five answers of the agreement scale, keeps in the base the respondents who answered Yes to the regular-use question and gave an answer to the item,
counts Agree and Strongly agree, and pools the samples without weights. An answer that the settings do not name stops the run.

`code/settings.json` holds every setting; `out/choices.tsv` gives each one its place in the paper. The item behind the paper's main share is a
choice of ours (C1): the paper does not tie it to a named statement in words.

## How to run it on the survey export

    python3 code/run_all.py <folder with the export files> --out <output folder>

Set the file names, sample labels, column headers and answer labels of the export in `code/settings.json` first.

## The tests, on made-up exports

    python3 test/test_all.py
    python3 test/make_fake.py <folder> <seed> [csv]

The made-up exports are written into a temporary folder and deleted. Their answers are invented and say nothing about the study.
