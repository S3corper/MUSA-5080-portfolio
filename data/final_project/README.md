# Which Five Schools?

MUSA 5080 final challenge · Frederick Abalo, Leo Leung, Yogi Patnaik, and Emmanuel Sampson.

This report tests a five-site school-zone screening rule and proposes how Philadelphia can evaluate a phased camera rollout. The forecast scores reported pedestrian/bicycle crashes, not crashes prevented.

## Reproduce the report

1. Install Quarto and R. In R, install the dependencies:
   ```r
   install.packages(c("dplyr", "tidyr", "tibble", "stringr", "forcats", "ggplot2",
                      "sf", "FNN", "spdep", "pROC", "knitr", "rmarkdown", "readr", "scales"))
   ```
2. From this folder, run `quarto render final_project.qmd`.
3. Open `final_project.html`. This is the page to publish to GitHub Pages from the team repository and link from each team member's portfolio. Keep the source QMD, README, and data folder in the repository. Use the published URL rather than a local path or raw GitHub file link.

The bundled files under `data/final_project/` are the inputs used in this report; no Census key is required. The run writes `results_asof.rds` under that folder. Older slides do not automatically use the new results.

## Data and dates

- [City crash data from PennDOT](https://opendataphilly.org/datasets/crashes/), cached as the three consolidated public extracts. The report documents which calendar years are used for each forecast and tests an additional year of release lag.
- [Philadelphia 2016 school facilities](https://www.pasda.psu.edu/uci/DataSummary.aspx?dataset=148), [2011 planning districts](https://www.pasda.psu.edu/uci/FullMetadataDisplay.aspx?file=Philadelphia_PlanningDistricts2011.xml), and [2016 City Council districts](https://opendataphilly.org/datasets/city-council-districts/).
- [2017 High Injury Network](https://www.arcgis.com/home/item.html?id=8bd00bf3435c41a288a557e3661953e8) and [spring 2016 SEPTA stops](https://www.pasda.psu.edu/uci/FullMetadataDisplay.aspx?file=SEPTAStopsByLineSpring2016.xml).
- [Census ACS five-year Summary Files](https://www.census.gov/programs-surveys/acs/data/summary-file.html) and vintage-matched tract boundaries. To retrieve the ACS tables from scratch, run `python fetch_acs_vintages.py data/final_project`.

The underlying crash records were reconstructed from later extracts; not every original annual release or later record correction can be verified. The November/December version of another data layer cannot be projected backward simply because it shares a year label.
