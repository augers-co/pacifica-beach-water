# How to rebuild the model yourself

The model in the paper is fitted to 448 tests of the ocean at the mouth of San Pedro Creek: 243 by San Mateo County and 205 by volunteers of the Surfrider Foundation's San Mateo County chapter.

## What is in this repository, and what is not

- **In the repository:** the county's results (public records), the daily rain and ground index as used in the paper, and the code.
- **Not in the repository:** Surfrider's results and the Linda Mar Water Quality Coalition's results, test by test. They belong to the groups that collected them, and each group publishes its own. This project used them as published and does not redistribute them. Summary tables built from them (typical counts by place, shares failing, agreement rates) are in `docs/review`.

Where each group publishes its results:

- Surfrider's Blue Water Task Force: https://bwtf.surfrider.org/ (San Mateo County chapter; site "Linda Mar Beach/San Pedro Creek").
- The Linda Mar Water Quality Coalition: https://www.lindamarwaterquality.org/test-results for its creek counts, and https://www.lindamarwaterquality.org/pcr for its genetic tests. Its four creek sites are also posted on the Blue Water Task Force site.
- San Mateo County: California's public database, https://data.ca.gov/dataset/surface-water-fecal-indicator-bacteria-results, and the county's weekly tables, https://drive.google.com/drive/folders/171NAXgey8FhasyTF34tdYJafFUIFNhK-.

## Route 1: from three files (about five minutes)

1. From the Blue Water Task Force site, open the San Mateo County chapter's site "Linda Mar Beach/San Pedro Creek" and use "Download Data" to save its results as a CSV file.
2. Run, from this folder:

       python3 replicate_from_csv.py --surfrider /path/to/your_download.csv

   It needs Python with numpy and pandas. It reads the county's rows from `pooled_tests_county_rows.csv` and the rain and ground index from `rain_and_ground_through_2026-12-07.csv`, both in this folder.

How the script chooses Surfrider's tests: enterococcus results at that one site from 3 January 2022 to 19 October 2026, one a day. On the one day with two results (20 October 2022) it takes the first listed, 134.

A correct rebuild prints:

- 448 tests: 243 county, 205 Surfrider.
- 289 failed (over 104): 150 county, 139 Surfrider. 123 far over (over 312).
- Weights 2.066, 0.628, -1.239.
- Ranking score with each year hidden in turn: 0.709 (0.758 for far over).

If your counts differ, Surfrider's record has probably been added to or corrected since 7 December 2026. Please open an issue saying what you got.

This route was first tested with the project's stored copy of Surfrider's record laid out as the site's download is. On 14 December 2026 it was tested again with a fresh download of Surfrider's yearly export files for 2022 to 2026 (the same service the project's pipeline reads), combined into one file, and gave the figures above. In that download the "collection date" column read "Invalid Date" on every row; the script then takes the date from the "stored collectionTime" column, in Pacific time. The site's "Download Data" button itself was not tested.

## Route 2: with the project's own pipeline

`pipeline/refresh.py` downloads the county's results, the rain record and Surfrider's results into a database on your own computer. Then:

    python3 pipeline/pooled_model.py --db data/pacifica.db --out some_folder

This builds the same table, fits the model, and also gives the forward-in-time scores, the 90% ranges and the four levels. Two cautions. The pipeline was written for the project's own machine and has not been tested from a fresh copy of the repository. And it downloads the rain record afresh; the provider revises that record from time to time, so the weights can differ from the paper's in the third digit. Route 1 uses the record exactly as the paper did.

## Rain and ground index

`rain_and_ground_through_2026-12-07.csv` has one row a day from 1 December 2021: the day's rain in millimetres (ERA5, through Open-Meteo), and the ground index through the day before. Rain over three days is the test day's rain plus the two days before. `docs/inferences.md` defines the index.
