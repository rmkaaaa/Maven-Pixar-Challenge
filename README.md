# Pixar · Audience ratings and worldwide gross

Maven Analytics challenge

## Method

The [public copy](https://github.com/santoshirc/Pixar-Films-Analysis) includes six tables and a dictionary. SQLite aggregates awards, genres and people before joining them to 28 film records. One production budget is missing. Gross divided by production budget excludes distribution costs and does not measure profit.

## Results

Median worldwide gross was $623.7M before 2020, $121.9M in 2020–22 and $1,097.2M in 2023–24. The last period has only two films. Spearman correlation between IMDb rating and gross falls from 0.403 to 0.319 outside 2020–22. Release mix matters. Figures are nominal. See [periods](periods.csv) and [missing values](coverage.csv).

![Worldwide gross and IMDb scores](releases.png)

[Full comparison](scores.csv)

В выборке из 28 фильмов связь рейтинга со сборами умеренная и зависит от периода. Причинную связь эти данные не устанавливают.

Git author and committer dates were reconstructed retrospectively to reflect a 2025 study schedule.
