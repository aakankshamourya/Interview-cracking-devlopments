from __future__ import annotations

from io import BytesIO
from pathlib import Path

import pandas as pd
import streamlit as st


st.set_page_config(
    page_title="Data Studio",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
    :root {
        --ink: #17233c;
        --muted: #78849b;
        --blue: #4666f5;
        --line: #e8edf5;
        --surface: #ffffff;
    }
    .stApp {
        background:
            radial-gradient(ellipse at 87% 1%, rgba(108, 132, 255, .10), transparent 25%),
            #f6f8fc;
        color: var(--ink);
        font-family: 'Segoe UI', 'Aptos', sans-serif;
    }
    h1, h2, h3, [data-testid="stMetricValue"] {
        font-family: 'Segoe UI', 'Aptos', sans-serif;
        letter-spacing: -.035em;
    }
    h1 { color: #17233c; font-weight: 800; }
    [data-testid="stSidebar"] {
        background: #fff;
        border-right: 1px solid var(--line);
    }
    [data-testid="stSidebar"] > div:first-child { padding-top: 1.4rem; }
    [data-testid="stMetric"] {
        background: var(--surface);
        border: 1px solid var(--line);
        border-radius: 16px;
        padding: 18px 20px;
        box-shadow: 0 5px 18px rgba(27, 46, 94, .035);
    }
    [data-testid="stMetricLabel"] { color: var(--muted); font-weight: 600; }
    [data-testid="stMetricValue"] { color: var(--ink); }
    [data-testid="stTabs"] button { font-weight: 600; }
    [data-testid="stDataFrame"] {
        border: 1px solid var(--line);
        border-radius: 14px;
        overflow: hidden;
    }
    div[data-testid="stVerticalBlockBorderWrapper"] {
        background: #fff;
        border: 1px solid var(--line);
        border-radius: 18px;
    }
    .eyebrow {
        color: #536cf3;
        font-size: .76rem;
        font-weight: 700;
        letter-spacing: .13em;
        text-transform: uppercase;
        margin-bottom: .35rem;
    }
    .hero-copy { color: #748099; font-size: 1.03rem; margin-top: -.45rem; }
    .dataset-badge {
        display: inline-block;
        color: #435bd8;
        background: #edf0ff;
        border-radius: 999px;
        padding: 6px 12px;
        font-size: .8rem;
        font-weight: 700;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


@st.cache_data(show_spinner=False)
def load_local_csv(path: str, modified_ns: int, size: int) -> pd.DataFrame:
    return pd.read_csv(path)


def discover_csv_files() -> list[Path]:
    app_dir = Path(__file__).resolve().parent
    data_dirs = (
        app_dir / "data",
        app_dir.parent / "data",
        app_dir.parent.parent / "data",
        Path.cwd() / "data",
    )
    csv_paths: dict[str, Path] = {}
    for data_dir in data_dirs:
        if data_dir.is_dir():
            for path in data_dir.rglob("*.csv"):
                csv_paths[str(path.resolve()).casefold()] = path.resolve()
    return sorted(csv_paths.values(), key=lambda path: (path.name.casefold(), str(path).casefold()))


def display_name(path: Path) -> str:
    return f"{path.name}  ·  {path.parent.name}"


local_files = discover_csv_files()
uploaded_files = st.sidebar.file_uploader(
    "Add your own CSV files",
    type=["csv"],
    accept_multiple_files=True,
    help="Upload one or more CSV files to explore alongside the project datasets.",
)

datasets: dict[str, tuple[str, str | bytes]] = {}
for path in local_files:
    datasets[f"local:{path}"] = (display_name(path), str(path))
for uploaded in uploaded_files or []:
    datasets[f"upload:{uploaded.name}:{uploaded.size}"] = (
        f"{uploaded.name}  ·  uploaded",
        uploaded.getvalue(),
    )

st.sidebar.markdown("---")
st.sidebar.markdown("#### Your datasets")
if datasets:
    st.sidebar.caption(f"{len(datasets)} CSV file{'s' if len(datasets) != 1 else ''} available")
    dataset_ids = list(datasets)
    if st.session_state.get("active_dataset") not in dataset_ids:
        st.session_state["active_dataset"] = dataset_ids[0]
    selected_id = st.sidebar.selectbox(
        "Choose a dataset",
        options=dataset_ids,
        format_func=lambda key: datasets[key][0],
        key="active_dataset",
        label_visibility="collapsed",
    )
    label, source = datasets[selected_id]
else:
    selected_id = None
    label = ""
    source = ""
    st.sidebar.info("No CSV files found yet. Upload one to get started.")

st.sidebar.markdown("---")
st.sidebar.caption("Data Studio  ·  Explore every row, your way")

st.markdown('<div class="eyebrow">Your data, in focus</div>', unsafe_allow_html=True)
st.title("CSV Data Studio")
st.markdown(
    '<p class="hero-copy">Search, filter, visualize, and export your datasets — all in one place.</p>',
    unsafe_allow_html=True,
)

if selected_id is None:
    st.info("Upload a CSV file from the sidebar, or add CSV files to a project `data` folder.")
    st.stop()

try:
    if selected_id.startswith("local:"):
        local_path = Path(source)
        stat = local_path.stat()
        dataframe = load_local_csv(str(local_path), stat.st_mtime_ns, stat.st_size)
    else:
        dataframe = pd.read_csv(BytesIO(source))
except (OSError, UnicodeDecodeError, pd.errors.ParserError, pd.errors.EmptyDataError, ValueError) as error:
    st.error(f"Could not read **{label}**: {error}")
    st.stop()

if dataframe.empty and len(dataframe.columns) == 0:
    st.warning(f"**{label}** does not contain any rows or columns.")
    st.stop()

original_rows = len(dataframe)
column_count = len(dataframe.columns)
missing_cells = int(dataframe.isna().sum().sum())
duplicate_rows = int(dataframe.duplicated().sum())

st.markdown(f'<span class="dataset-badge">{label}</span>', unsafe_allow_html=True)
metric_cols = st.columns(4)
metric_cols[0].metric("Total rows", f"{original_rows:,}")
metric_cols[1].metric("Columns", f"{column_count:,}")
metric_cols[2].metric("Missing cells", f"{missing_cells:,}")
metric_cols[3].metric("Duplicate rows", f"{duplicate_rows:,}")

st.sidebar.markdown("#### Refine this dataset")
search_term = st.sidebar.text_input(
    "Search all text columns",
    placeholder="e.g. borough, year, topic...",
    help="Matches are searched across every text column.",
)
filtered = dataframe.copy()
if search_term:
    text_columns = filtered.select_dtypes(include=["object", "string", "category"]).columns
    if len(text_columns):
        matches = pd.Series(False, index=filtered.index)
        for column in text_columns:
            matches |= filtered[column].astype("string").str.contains(
                search_term, case=False, regex=False, na=False
            )
        filtered = filtered.loc[matches]

categorical_columns = [
    column
    for column in dataframe.select_dtypes(include=["object", "string", "category", "bool"]).columns
    if dataframe[column].nunique(dropna=True) <= 200
]
if categorical_columns:
    categorical_column = st.sidebar.selectbox(
        "Category filter",
        options=["None"] + categorical_columns,
    )
    if categorical_column != "None":
        category_values = sorted(
            dataframe[categorical_column].dropna().unique().tolist(),
            key=lambda value: str(value).casefold(),
        )
        selected_values = st.sidebar.multiselect(
            "Keep values",
            options=category_values,
            placeholder="All values",
        )
        if selected_values:
            filtered = filtered[filtered[categorical_column].isin(selected_values)]

numeric_columns = dataframe.select_dtypes(include="number").columns.tolist()
if numeric_columns:
    numeric_column = st.sidebar.selectbox(
        "Numeric range",
        options=["None"] + numeric_columns,
    )
    if numeric_column != "None":
        values = pd.to_numeric(dataframe[numeric_column], errors="coerce").dropna()
        if not values.empty:
            minimum = float(values.min())
            maximum = float(values.max())
            if minimum < maximum:
                lower, upper = st.sidebar.slider(
                    f"{numeric_column} range",
                    min_value=minimum,
                    max_value=maximum,
                    value=(minimum, maximum),
                )
                numeric_values = pd.to_numeric(filtered[numeric_column], errors="coerce")
                filtered = filtered[numeric_values.between(lower, upper)]
            else:
                st.sidebar.caption(f"{numeric_column} has one distinct numeric value.")

st.markdown("")
tabs = st.tabs(["Explore", "Visualize", "Column profile"])

with tabs[0]:
    header_cols = st.columns([3, 1])
    header_cols[0].subheader("Explore your rows")
    header_cols[0].caption(
        f"Showing {len(filtered):,} of {original_rows:,} rows after search and filters."
    )
    preview_rows = header_cols[1].selectbox(
        "Rows per view",
        options=[25, 50, 100, 250, 500],
        index=2,
    )
    visible_columns = st.multiselect(
        "Visible columns",
        options=dataframe.columns.tolist(),
        default=dataframe.columns.tolist(),
        help="Choose which columns to show in the table and downloaded file.",
    )
    if visible_columns:
        st.dataframe(
            filtered.loc[:, visible_columns].head(preview_rows),
            use_container_width=True,
            height=500,
            hide_index=True,
        )
        export = filtered.loc[:, visible_columns].to_csv(index=False).encode("utf-8")
        st.download_button(
            "Download filtered CSV",
            data=export,
            file_name=f"{Path(label.split('  ·  ')[0]).stem}_filtered.csv",
            mime="text/csv",
            type="primary",
        )
    else:
        st.info("Select at least one column to show the table.")

with tabs[1]:
    st.subheader("Visualize your data")
    st.caption("Build a quick chart from the rows currently in view.")
    chart_mode = st.radio(
        "Chart type",
        options=["Distribution", "Compare columns"],
        horizontal=True,
    )
    if dataframe.columns.empty:
        st.info("This dataset has no columns to chart.")
    elif chart_mode == "Distribution":
        distribution_column = st.selectbox("Column to explore", dataframe.columns.tolist())
        series = filtered[distribution_column].dropna()
        if series.empty:
            st.info("There are no values for this column with the current filters.")
        elif pd.api.types.is_numeric_dtype(series):
            bin_count = st.slider("Histogram bins", min_value=5, max_value=40, value=20)
            if series.nunique() == 1:
                distribution = series.value_counts().sort_index()
                distribution.index = distribution.index.map(str)
                st.bar_chart(distribution, height=360)
            else:
                binned = pd.cut(series, bins=bin_count, include_lowest=True)
                distribution = binned.value_counts(sort=False)
                distribution.index = distribution.index.map(str)
                st.bar_chart(distribution, height=360)
        else:
            distribution = series.astype("string").value_counts().head(20)
            st.bar_chart(distribution, height=360)
            if series.nunique() > 20:
                st.caption("Showing the 20 most common values.")
    else:
        if not numeric_columns:
            st.info("This dataset has no numeric columns to compare.")
        else:
            compare_cols = st.columns(3)
            x_column = compare_cols[0].selectbox("X axis", dataframe.columns.tolist())
            y_options = [column for column in numeric_columns]
            default_y = y_options[0]
            y_column = compare_cols[1].selectbox(
                "Numeric Y axis",
                y_options,
                index=y_options.index(default_y),
            )
            chart_style = compare_cols[2].selectbox(
                "Display",
                ["Bar", "Line", "Area", "Scatter"],
            )
            chart_data = filtered[[x_column, y_column]].dropna()
            if chart_data.empty:
                st.info("There are no values to chart with the current filters.")
            else:
                if chart_style in {"Bar", "Line", "Area"} and not pd.api.types.is_numeric_dtype(
                    chart_data[x_column]
                ):
                    chart_data = chart_data.groupby(x_column, as_index=False)[y_column].mean()
                if chart_style == "Scatter" and len(chart_data) > 5000:
                    chart_data = chart_data.sample(n=5000, random_state=0)
                    st.caption("Scatter plot sampled to 5,000 rows for readability.")
                if chart_style == "Bar":
                    st.bar_chart(chart_data, x=x_column, y=y_column, height=360)
                elif chart_style == "Line":
                    st.line_chart(chart_data, x=x_column, y=y_column, height=360)
                elif chart_style == "Area":
                    st.area_chart(chart_data, x=x_column, y=y_column, height=360)
                else:
                    st.scatter_chart(chart_data, x=x_column, y=y_column, height=360)

with tabs[2]:
    st.subheader("Column profile")
    st.caption("Understand data types, completeness, and cardinality at a glance.")
    profile = pd.DataFrame(
        {
            "Column": dataframe.columns.astype(str),
            "Data type": [str(dtype) for dtype in dataframe.dtypes],
            "Non-empty": [int(dataframe[column].notna().sum()) for column in dataframe.columns],
            "Missing": [int(dataframe[column].isna().sum()) for column in dataframe.columns],
            "Unique values": [int(dataframe[column].nunique(dropna=True)) for column in dataframe.columns],
        }
    )
    st.dataframe(profile, use_container_width=True, hide_index=True)
