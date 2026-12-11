"""
Data Analysis Explorer
Interactive CSV analysis using Gradio, Pandas, NumPy, and Plotly.

Run:
    pip install -r requirements.txt
    python app.py
"""

from __future__ import annotations

import gradio as gr
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go



# CSV loading and dataset profile


def load_csv(file_obj):
    """Load a CSV file and make its column names unique."""
    if file_obj is None:
        return None, "Please upload a CSV file first."

    path = file_obj.name if hasattr(file_obj, "name") else str(file_obj)

    try:
        df = pd.read_csv(path)
        if df.empty:
            return None, "The CSV file is empty."

        names = []
        seen = {}
        for index, column in enumerate(df.columns):
            name = str(column).strip() or f"column_{index + 1}"
            seen[name] = seen.get(name, 0) + 1
            names.append(name if seen[name] == 1 else f"{name}_{seen[name]}")
        df.columns = names

        return df, f"Successfully loaded **{len(df):,} rows** and **{len(df.columns)} columns**."
    except Exception as error:
        return None, f"Unable to read the CSV: {error}"


def profile_data(df):
    """Create a readable dataset overview and statistics tables."""
    if df is None:
        return "Upload a CSV file to begin.", None, None

    missing = df.isna().sum()
    duplicates = int(df.duplicated().sum())
    numeric = df.select_dtypes(include=np.number)

    overview = [
        "## Dataset overview",
        f"- **Rows:** {len(df):,}",
        f"- **Columns:** {len(df.columns)}",
        f"- **Numeric columns:** {len(numeric.columns)}",
        f"- **Categorical/other columns:** {len(df.columns) - len(numeric.columns)}",
        f"- **Missing cells:** {int(missing.sum()):,}",
        f"- **Duplicate rows:** {duplicates:,}",
        "",
        "## Column information",
    ]

    for column in df.columns:
        overview.append(
            f"- **{column}** — `{df[column].dtype}`, "
            f"{df[column].nunique(dropna=True):,} unique values, "
            f"{int(missing[column])} missing"
        )

    if len(numeric.columns):
        overview.extend(["", "## Numeric highlights"])
        for column in numeric.columns:
            overview.append(
                f"- **{column}:** mean {df[column].mean():.3g}, "
                f"median {df[column].median():.3g}, "
                f"min {df[column].min():.3g}, max {df[column].max():.3g}"
            )

    stats = df.describe(include="all").transpose().reset_index(names="column")
    missing_table = pd.DataFrame({
        "column": df.columns,
        "missing_count": [int(missing[c]) for c in df.columns],
        "missing_percent": [round(float(missing[c] / len(df) * 100), 2) for c in df.columns],
        "unique_values": [int(df[c].nunique(dropna=True)) for c in df.columns],
        "data_type": [str(df[c].dtype) for c in df.columns],
    })

    return "\n".join(overview), df.head(15), stats, missing_table



# Interactive graphs


def create_graph(df, chart_type, x_col, y_col, group_col, bins, max_rows):
    """Build a Plotly chart from the user's selected columns."""
    if df is None:
        return go.Figure().update_layout(title="Upload a CSV file first.")

    if not x_col or x_col not in df.columns:
        return go.Figure().update_layout(title="Choose a valid column.")

    data = df.copy()
    if len(data) > int(max_rows):
        data = data.sample(int(max_rows), random_state=42)

    color = group_col if group_col in data.columns and group_col != "None" else None

    try:
        if chart_type == "Histogram":
            fig = px.histogram(data, x=x_col, color=color, nbins=int(bins),
                            title=f"Distribution of {x_col}")

        elif chart_type == "Scatter plot":
            if not y_col or y_col not in data.columns:
                raise ValueError("Choose a y-axis column.")
            fig = px.scatter(data, x=x_col, y=y_col, color=color,
                             hover_data=list(data.columns[:min(5, len(data.columns))]),
                             title=f"{y_col} compared with {x_col}")

        elif chart_type == "Box plot":
            if y_col and y_col != x_col and y_col in data.columns:
                fig = px.box(data, x=x_col, y=y_col, color=color,
                             title=f"Distribution of {y_col} by {x_col}")
            else:
                fig = px.box(data, y=x_col, color=color, title=f"Box plot of {x_col}")

        elif chart_type == "Bar chart":
            counts = data[x_col].astype(str).value_counts().head(30)
            plot_data = counts.rename_axis(x_col).reset_index(name="count")
            fig = px.bar(plot_data, x=x_col, y="count",
                         title=f"Frequency of values in {x_col}")

        elif chart_type == "Line chart":
            if not y_col or y_col not in data.columns:
                raise ValueError("Choose a y-axis column.")
            if not pd.api.types.is_numeric_dtype(data[y_col]):
                raise ValueError("The y-axis must be numeric for a line chart.")
            fig = px.line(data.sort_values(x_col), x=x_col, y=y_col,
                          color=color, markers=True, title=f"{y_col} over {x_col}")

        elif chart_type == "Correlation heatmap":
            numeric = data.select_dtypes(include=np.number)
            if numeric.shape[1] < 2:
                raise ValueError("A correlation heatmap needs at least two numeric columns.")
            fig = px.imshow(numeric.corr(), text_auto=".2f", aspect="auto",
                            color_continuous_scale="RdBu_r", zmin=-1, zmax=1,
                            title="Correlation between numeric columns")

        elif chart_type == "Pie chart":
            counts = data[x_col].astype(str).value_counts().head(15)
            fig = px.pie(names=counts.index, values=counts.values,
                         title=f"Composition of {x_col}")

        else:
            raise ValueError("Select a supported chart type.")

        fig.update_layout(template="plotly_white", height=520)
        return fig

    except Exception as error:
        return go.Figure().update_layout(title=f"Unable to create graph: {error}")


# Data analysis tools

def analyze_columns(df, first_col, second_col):
    """Calculate descriptive statistics and relationships between two columns."""
    if df is None:
        return "Upload a CSV file first.", None

    if not first_col or first_col not in df.columns:
        return "Choose a valid first column.", None

    first = df[first_col]
    details = [
        f"## Analysis of {first_col}",
        f"- Non-missing values: {first.notna().sum():,}",
        f"- Missing values: {first.isna().sum():,}",
        f"- Unique values: {first.nunique(dropna=True):,}",
        f"- Most common value: {first.mode().iloc[0] if not first.mode().empty else 'N/A'}",
    ]

    if pd.api.types.is_numeric_dtype(first):
        details.extend([
            f"- Mean: {first.mean():.4f}",
            f"- Median: {first.median():.4f}",
            f"- Standard deviation: {first.std():.4f}",
            f"- Minimum: {first.min():.4f}",
            f"- Maximum: {first.max():.4f}",
            f"- Range: {first.max() - first.min():.4f}",
        ])

    comparison = None
    if second_col and second_col in df.columns and second_col != first_col:
        second = df[second_col]
        details.extend(["", f"## Relationship with {second_col}"])
        paired = df[[first_col, second_col]].dropna()

        if (pd.api.types.is_numeric_dtype(first)
                and pd.api.types.is_numeric_dtype(second)):
            correlation = paired[first_col].corr(paired[second_col])
            details.append(f"- **Pearson correlation:** {correlation:.4f}")
            details.append(
                "Interpretation: values closer to +1 indicate a positive linear relationship; "
                "values closer to -1 indicate a negative linear relationship; values near 0 "
                "indicate a weak linear relationship."
            )
            comparison = px.scatter(
                paired, x=first_col, y=second_col, trendline="ols",
                title=f"{first_col} vs. {second_col}", template="plotly_white"
            )
        else:
            grouped = df.groupby(first_col, dropna=False)[second_col].agg(
                count="count", unique_values="nunique"
            ).reset_index().head(30)
            comparison = px.bar(
                grouped, x=first_col, y="count",
                title=f"Number of {second_col} values by {first_col}",
                template="plotly_white"
            )

    return "\n".join(details), comparison


def clean_data(df, missing_method, duplicate_action):
    """Apply selected cleaning actions and return a cleaned dataframe."""
    if df is None:
        return None, "Upload a CSV file first."

    cleaned = df.copy()
    before_rows = len(cleaned)
    before_missing = int(cleaned.isna().sum().sum())

    if duplicate_action == "Remove duplicate rows":
        cleaned = cleaned.drop_duplicates()

    if missing_method == "Remove rows with missing values":
        cleaned = cleaned.dropna()
    elif missing_method == "Fill numeric with mean, categories with mode":
        for column in cleaned.columns:
            if cleaned[column].isna().any():
                if pd.api.types.is_numeric_dtype(cleaned[column]):
                    mean_value = cleaned[column].mean()
                    cleaned[column] = cleaned[column].fillna(mean_value)
                else:
                    mode = cleaned[column].mode(dropna=True)
                    if not mode.empty:
                        cleaned[column] = cleaned[column].fillna(mode.iloc[0])
    elif missing_method == "Fill missing values with 0 / Unknown":
        for column in cleaned.columns:
            fill_value = 0 if pd.api.types.is_numeric_dtype(cleaned[column]) else "Unknown"
            cleaned[column] = cleaned[column].fillna(fill_value)

    message = (
        "## Cleaning summary\n"
        f"- Rows before: {before_rows:,}\n"
        f"- Rows after: {len(cleaned):,}\n"
        f"- Duplicate rows removed: {before_rows - len(df.drop_duplicates()):,}\n"
        f"- Missing cells before: {before_missing:,}\n"
        f"- Missing cells after: {int(cleaned.isna().sum().sum()):,}\n"
        "\nThe cleaned dataset is available in the table and download button."
    )
    return cleaned, message


def export_csv(df):
    """Write a dataframe to a downloadable CSV file."""
    if df is None:
        return None
    path = "cleaned_data.csv"
    df.to_csv(path, index=False)
    return path



# Gradio interface

with gr.Blocks(title="Data Science Explorer") as app:
    dataset_state = gr.State(None)
    cleaned_state = gr.State(None)

    gr.Markdown(
        """
        # Data Science Explorer
        **An interactive data science lab — explore, visualize, compare, and clean your own data.**

        Upload a CSV file and investigate what it contains. This application focuses on descriptive statistics, data relationships,
        visualization, and data cleaning.
        """
    )

    with gr.Row():
        upload = gr.File(label="Upload your CSV file", file_types=[".csv"], type="filepath")
        load_btn = gr.Button("Load dataset", variant="primary")
    status = gr.Markdown("No dataset loaded.")

    with gr.Tabs():
        with gr.Tab("1 · Dataset overview"):
            overview = gr.Markdown("Upload a dataset to see its profile.")
            with gr.Row():
                preview = gr.Dataframe(label="Dataset preview", interactive=False)
                statistics = gr.Dataframe(label="Descriptive statistics", interactive=False)
            missing_table = gr.Dataframe(label="Column quality report", interactive=False)

        with gr.Tab("2 · Visualize"):
            gr.Markdown("Choose a chart and columns to explore patterns in your data.")
            with gr.Row():
                chart_type = gr.Dropdown(
                    ["Histogram", "Scatter plot", "Box plot", "Bar chart",
                     "Line chart", "Correlation heatmap", "Pie chart"],
                    value="Histogram", label="Chart type"
                )
                x_col = gr.Dropdown(label="Main / X column")
                y_col = gr.Dropdown(label="Y column (if required)")
                group_col = gr.Dropdown(choices=["None"], value="None", label="Group / color by")
            with gr.Row():
                bin_count = gr.Slider(5, 80, value=30, step=1, label="Histogram bins")
                max_rows = gr.Slider(100, 10000, value=3000, step=100, label="Maximum plotted rows")
                graph_btn = gr.Button("Generate visualization", variant="primary")
            graph_output = gr.Plot(label="Interactive chart")

        with gr.Tab("3 · Statistics and relationships"):
            gr.Markdown(
                "Calculate descriptive statistics for a selected column and explore how two "
                "columns relate. Numeric pairs include a Pearson correlation calculation."
            )
            with gr.Row():
                analysis_first = gr.Dropdown(label="First column")
                analysis_second = gr.Dropdown(label="Compare with (optional)")
                analyze_btn = gr.Button("Analyze columns", variant="primary")
            analysis_output = gr.Markdown()
            comparison_plot = gr.Plot()

        with gr.Tab("4 · Clean and export"):
            gr.Markdown(
                "Experiment with common data-cleaning operations. These actions create a cleaned "
                "copy; your original uploaded dataset remains unchanged."
            )
            with gr.Row():
                missing_method = gr.Dropdown(
                    [
                        "Leave missing values unchanged",
                        "Remove rows with missing values",
                        "Fill numeric with mean, categories with mode",
                        "Fill missing values with 0 / Unknown",
                    ],
                    value="Leave missing values unchanged",
                    label="Handle missing values"
                )
                duplicate_action = gr.Dropdown(
                    ["Keep duplicates", "Remove duplicate rows"],
                    value="Keep duplicates", label="Duplicate rows"
                )
                clean_btn = gr.Button("Clean dataset", variant="primary")
            clean_report = gr.Markdown()
            cleaned_preview = gr.Dataframe(label="Cleaned dataset preview", interactive=False)
            download_btn = gr.Button("Prepare cleaned CSV")
            download_file = gr.File(label="Download cleaned CSV")

    gr.Markdown(
        """
        ---
        **What to look for:** distributions show how values are spread; correlations describe
        linear association, not proof of causation; box plots help reveal outliers; and cleaning
        choices can affect the conclusions you draw. Always keep a copy of your original data.
        """
    )

    def on_load(file):
        df, message = load_csv(file)
        if df is None:
            empty = gr.update(choices=[], value=None)
            return None, message, "No dataset loaded.", None, None, None, empty, empty, empty, empty, None

        info, head, stats, missing = profile_data(df)
        columns = list(df.columns)
        numeric_cols = df.select_dtypes(include=np.number).columns.tolist()
        default_x = numeric_cols[0] if numeric_cols else columns[0]
        default_y = numeric_cols[1] if len(numeric_cols) > 1 else (
            columns[1] if len(columns) > 1 else columns[0]
        )
        choices = gr.update(choices=columns, value=default_x)
        y_choices = gr.update(choices=columns, value=default_y)
        second_choices = gr.update(choices=["None"] + columns, value="None")
        return (
            df, message, info, head, stats, missing,
            choices, y_choices, choices, second_choices, None
        )

    load_btn.click(
        on_load,
        inputs=upload,
        outputs=[
            dataset_state, status, overview, preview, statistics, missing_table,
            x_col, y_col, analysis_first, analysis_second, cleaned_state
        ]
    ).then(
        lambda df: gr.update(choices=["None"] + (list(df.columns) if df is not None else []),
                             value="None"),
        inputs=dataset_state,
        outputs=group_col
    )

    graph_btn.click(
        create_graph,
        inputs=[dataset_state, chart_type, x_col, y_col, group_col, bin_count, max_rows],
        outputs=graph_output
    )

    analyze_btn.click(
        analyze_columns,
        inputs=[dataset_state, analysis_first, analysis_second],
        outputs=[analysis_output, comparison_plot]
    )

    def clean_wrapper(df, missing, duplicates):
        result, message = clean_data(df, missing, duplicates)
        if result is None:
            return None, message, None
        return result, message, result.head(100)

    clean_btn.click(
        clean_wrapper,
        inputs=[dataset_state, missing_method, duplicate_action],
        outputs=[cleaned_state, clean_report, cleaned_preview]
    )

    download_btn.click(
        export_csv,
        inputs=cleaned_state,
        outputs=download_file
    )

if __name__ == "__main__":
    app.launch(share=True, theme=gr.themes.Soft(),inbrowser=True)
