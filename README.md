# Gender Gap in College Degrees

An interactive exploration of the historical gender composition of bachelor's
degrees awarded across 17 fields in the United States (1970–2011). This project
began as a data visualization notebook and now includes a Streamlit dashboard
for filtering, comparing, and downloading the data.

## Live demo

Run the app locally with the steps below, or deploy this repository to
[Streamlit Community Cloud](https://streamlit.io/cloud) with `app.py` as the
entry point.

![gender-gap](image.png)

![gender-gap-trend](image-1.png)

## Dashboard features

- Filter by degree group, individual field, and year range.
- Compare time trends against a 50% reference line and a descriptive 45–55%
  near-parity band.
- Compare the latest selected year across all fields and rank changes in
  women's share in percentage points.
- Review a field-level summary and download the selected years as CSV.
- Read the source and interpretation caveats alongside the results.

## Run locally

```bash
python -m venv .venv
```

Activate the virtual environment, then install and launch:

```bash
python -m pip install -r requirements.txt
streamlit run app.py
```

The app opens in a browser. The CSV is bundled in the repository; no external
data service or credentials are required.

## Run tests

```bash
python -m unittest discover -s tests
```

## Data and interpretation

`percent-bachelors-degrees-women-usa.csv` contains the percentage of bachelor's
degrees awarded to women in each listed field, by year. The dashboard calculates
changes as end-of-period share minus start-of-period share and labels the result
in **percentage points**. "Near parity" is a descriptive 45–55% range, not a
statistical significance threshold.

This historical dataset does not measure enrollment, workforce outcomes, or
causes. Its source framing is binary; results should not be used to infer
individual outcomes or present-day conditions.

## Analysis notebook

The guided analysis and exported visualization are available in the following formats:

- [Jupyter notebook](Visualizing%20The%20Gender%20Gap%20In%20College%20Degrees.ipynb)
- [Exported HTML](Visualizing%20The%20Gender%20Gap%20In%20College%20Degrees.html)
- [visualization](gender_degrees.png)
