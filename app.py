from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from analysis import DATA_FILE, DEGREE_GROUPS, load_data, summarize_fields


st.set_page_config(
    page_title="Gender Gap in College Degrees",
    page_icon="📊",
    layout="wide",
)


@st.cache_data
def get_data():
    return load_data(DATA_FILE)


try:
    data = get_data()
except (OSError, ValueError, pd.errors.ParserError) as error:
    st.error(f"Could not load the project dataset: {error}")
    st.stop()

degree_fields = [column for column in data.columns if column != "Year"]
available_groups = {
    group: [field for field in fields if field in degree_fields]
    for group, fields in DEGREE_GROUPS.items()
}

st.title("The gender gap in college degrees")
st.markdown(
    "Explore how the share of **bachelor's degrees awarded to women** changed across "
    "17 fields from 1970 to 2011."
)
st.caption(
    "This historical dataset describes the gender composition of degrees awarded. "
    "It does not measure enrollment, workforce outcomes, or the causes of change."
)

with st.sidebar:
    st.header("Explore the data")
    selected_groups = st.multiselect(
        "Degree groups",
        options=list(available_groups),
        default=["STEM"],
    )
    group_fields = [
        field for group in selected_groups for field in available_groups[group]
    ]
    selected_fields = st.multiselect(
        "Degree fields",
        options=group_fields,
        default=group_fields,
        help="Choose one or more fields to show in the trend chart.",
    )
    min_year, max_year = int(data["Year"].min()), int(data["Year"].max())
    start_year, end_year = st.slider(
        "Year range",
        min_value=min_year,
        max_value=max_year,
        value=(min_year, max_year),
        step=1,
    )

period_data = data.loc[data["Year"].between(start_year, end_year)].copy()
summary = summarize_fields(period_data, start_year, end_year)
latest_year = int(period_data["Year"].max())
latest_summary = summary.sort_values("End (%)", ascending=False)
near_parity_count = int(latest_summary["Parity status"].eq("Near parity").sum())
women_majority_count = int(latest_summary["End (%)"].gt(50).sum())
largest_increase = summary.loc[summary["Change (pp)"].idxmax()]
largest_decrease = summary.loc[summary["Change (pp)"].idxmin()]

metric_columns = st.columns(4)
metric_columns[0].metric("Years covered", f"{start_year}–{end_year}")
metric_columns[1].metric(
    f"Fields near parity in {latest_year}", f"{near_parity_count} / {len(summary)}"
)
metric_columns[2].metric(
    f"Fields above 50% in {latest_year}", f"{women_majority_count} / {len(summary)}"
)
metric_columns[3].metric(
    "Largest increase in selected period",
    f"{largest_increase['Change (pp)']:+.1f} pp",
    help=f"{largest_increase['Degree']} from {start_year} to {end_year}",
)

tab_trends, tab_comparison, tab_data = st.tabs(
    ["Trends", "Field comparison", "Data & methodology"]
)

with tab_trends:
    st.subheader("How the share changed over time")
    if selected_fields:
        chart_data = period_data[["Year"] + selected_fields].melt(
            id_vars="Year",
            var_name="Degree field",
            value_name="Share of degrees awarded to women (%)",
        )
        figure = px.line(
            chart_data,
            x="Year",
            y="Share of degrees awarded to women (%)",
            color="Degree field",
            markers=False,
            template="plotly_white",
            color_discrete_sequence=px.colors.qualitative.Bold,
        )
        figure.add_hrect(
            y0=45,
            y1=55,
            fillcolor="#6c8ebf",
            opacity=0.10,
            line_width=0,
            annotation_text="Near parity band",
            annotation_position="top left",
        )
        figure.add_hline(y=50, line_dash="dash", line_color="#526171")
        figure.update_layout(
            height=500,
            hovermode="x unified",
            legend_title_text="Degree field",
            yaxis=dict(range=[0, 100], ticksuffix="%"),
            xaxis=dict(dtick=max(1, (end_year - start_year) // 8)),
            margin=dict(l=20, r=20, t=30, b=20),
        )
        st.plotly_chart(figure, use_container_width=True)
    else:
        st.info("Select at least one degree field in the sidebar to display trends.")

    st.markdown(
        f"**Largest increase:** {largest_increase['Degree']} "
        f"({largest_increase['Change (pp)']:+.1f} percentage points). "
        f"**Largest decrease:** {largest_decrease['Degree']} "
        f"({largest_decrease['Change (pp)']:+.1f} percentage points) "
        f"between {start_year} and {end_year}."
    )
    st.caption(
        "The shaded band marks 45–55% as a descriptive near-parity range; it is not "
        "a statistical significance threshold."
    )

with tab_comparison:
    st.subheader(f"Latest-year composition: {latest_year}")
    st.markdown(
        "Fields are ordered by the percentage of degrees awarded to women. "
        "The 50% line marks an equal share."
    )
    comparison = latest_summary.sort_values("End (%)")
    comparison_figure = go.Figure()
    comparison_figure.add_trace(
        go.Bar(
            x=comparison["End (%)"],
            y=comparison["Degree"],
            orientation="h",
            marker_color=[
                "#b85c5c" if value < 45 else "#4b8f8c" if value > 55 else "#7286a5"
                for value in comparison["End (%)"]
            ],
            customdata=comparison[["Change (pp)", "Parity status"]],
            hovertemplate=(
                "%{y}<br>Women: %{x:.1f}%<br>"
                "Change: %{customdata[0]:+.1f} pp<br>"
                "%{customdata[1]}<extra></extra>"
            ),
        )
    )
    comparison_figure.add_vline(x=50, line_dash="dash", line_color="#263445")
    comparison_figure.update_layout(
        template="plotly_white",
        height=650,
        xaxis=dict(range=[0, 100], ticksuffix="%"),
        yaxis_title="",
        margin=dict(l=20, r=20, t=20, b=20),
    )
    st.plotly_chart(comparison_figure, use_container_width=True)

    st.subheader("Change by field")
    change_figure = px.bar(
        summary.sort_values("Change (pp)"),
        x="Change (pp)",
        y="Degree",
        orientation="h",
        color="Change (pp)",
        color_continuous_scale="RdBu",
        color_continuous_midpoint=0,
        template="plotly_white",
        labels={"Change (pp)": "Change in women's share (percentage points)"},
    )
    change_figure.add_vline(x=0, line_color="#263445")
    change_figure.update_layout(
        height=600,
        coloraxis_showscale=False,
        yaxis_title="",
        margin=dict(l=20, r=20, t=20, b=20),
    )
    st.plotly_chart(change_figure, use_container_width=True)

with tab_data:
    st.subheader("Field summary for the selected period")
    display_summary = summary.sort_values("End (%)", ascending=False).copy()
    display_summary["Start (%)"] = display_summary["Start (%)"].round(1)
    display_summary["End (%)"] = display_summary["End (%)"].round(1)
    display_summary["Change (pp)"] = display_summary["Change (pp)"].round(1)
    display_summary["Average (%)"] = display_summary["Average (%)"].round(1)
    st.dataframe(display_summary, use_container_width=True, hide_index=True)

    csv_bytes = period_data.to_csv(index=False).encode("utf-8")
    st.download_button(
        "Download selected years as CSV",
        data=csv_bytes,
        file_name=f"college-degrees-{start_year}-{end_year}.csv",
        mime="text/csv",
    )

    with st.expander("Data source and interpretation"):
        st.markdown(
            f"""
            - **Source file:** `{Path(DATA_FILE).name}` in this repository.
            - **Coverage:** {min_year}–{max_year}; {len(degree_fields)} degree fields.
            - **Measure:** percentage of bachelor's degrees in each field awarded to women.
            - **Change:** end-of-period share minus start-of-period share, in percentage
              points (not percent growth).
            - **Parity status:** near parity means 45–55% inclusive; above/below means
              outside that band.
            - **Caveat:** the source is historical and binary in its gender framing.
              It should not be used to infer individual outcomes, present-day conditions,
              or causal explanations.
            """
        )
