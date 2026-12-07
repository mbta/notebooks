import marimo

__generated_with = "0.26.1"
app = marimo.App(
    width="medium",
    app_title="Data Investigations with Marimo",
    layout_file="layouts/notebook.slides.json",
    css_file="style.css",
)

with app.setup(hide_code=True):
    import random

    import altair as alt
    import marimo as mo
    import polars as pl

    mo.sql(
        f"""
        INSTALL AWS;

        LOAD ICU;

        LOAD AWS;

        CREATE OR REPLACE SECRET secret (TYPE s3, PROVIDER credential_chain);

        ATTACH 's3://mbta-ctd-dataplatform-archive/lamp/catalog.db' AS lamp;
        """,
        output=False
    )


@app.cell(hide_code=True)
def _():
    mo.md(r"""
    # Data Investigations with Marimo

    notebooks: they’re neat!
    """)


@app.cell(hide_code=True)
def _():
    mo.md(r"""
    ## Data
    LAMP is neat
    """)


@app.cell(hide_code=True)
def _():
    mo.output.append(mo.md("Lightswitch for realtime history"))

    _sql = """
    SELECT
        *
    FROM
        lamp.read_ymd (
            "RT_VEHICLE_POSITIONS",
            DATE '2026-12-01',
            DATE '2026-12-03'
        )
    WHERE
        vehicle_vehicle_id = 'y1337'
    ORDER BY
        vehicle_timestamp ASC
    """

    mo.output.append(mo.md(f"```sql\n{_sql}\n```"))

    mo.output.append(mo.sql(_sql, output=False))


@app.cell(hide_code=True)
def _():
    mo.output.append(mo.md("Static GTFS archives"))

    _sql = """
    SELECT
        *
    FROM
        read_parquet('https://performancedata.mbta.com/lamp/gtfs_archive/2026/routes.parquet')
    WHERE
        gtfs_active_date <= 20261201 AND gtfs_end_date >= 20261203
    ORDER BY
        route_sort_order ASC
    """

    mo.output.append(mo.md(f"```sql\n{_sql}\n```"))

    mo.output.append(mo.sql(_sql, output=False))


@app.cell(hide_code=True)
def _():
    mo.md(r"""
    ## Notebooks
    REPL session as code
    """)


@app.cell(hide_code=True)
def _():
    mo.md(r"""
    ### Python REPL

    ```python
    >>> foo = 2 + 2
    >>> foo * foo
    16
    ```
    """)


@app.cell(hide_code=True)
def _():
    mo.md(r"""
    ### Jupyter

    ![Jupyter screenshot](public/jupyter-screenshot.png)

    ```json
    {
        "cells": [
            {
                "cell_type": "code",
                "source": "foo = 2 + 2",
                "outputs": [],
                "execution_count": 1
            },
            {
                "cell_type": "code",
                "source": "foo * foo",
                "outputs": [
                    {
                        "execution_count": 2,
                        "output_type": "execute_result",
                        "data": {"text/plain": "16"}
                    }
                ],
                "execution_count": 2
            }
        ]
    }
    ```
    """)


@app.cell(hide_code=True)
def _():
    mo.md(r"""
    ### Marimo

    ![Marimo screenshot](public/marimo-screenshot.png)

    ```python
    @app.cell
    def _():
        foo = 2 + 2
        return (foo,)

    @app.cell
    def _(foo):
        foo * foo
    ```
    """)


@app.cell(hide_code=True)
def _():
    mo.md(r"""
    ## Cool Stuff
    """)


@app.cell(hide_code=True)
def _():
    # presumably for auto rerun reasons, you can’t create an input in the same cell that you use it,
    # so creating these ahead of time
    awesomeness = mo.ui.slider(start=3, stop=10, step=1, value=6, label="Awesomeness")
    approx_slope = mo.ui.slider(start=-5, stop=5, step=0.1, value=1, label="Approx. Slope")
    built_the_chart = mo.ui.checkbox(value=False, label="Built the chart?")
    return approx_slope, awesomeness, built_the_chart


@app.cell(hide_code=True)
def _(awesomeness):
    mo.md(rf"""
    ### Inputs

    ```python
    awesomeness = mo.ui.slider(start=3, stop=10, step=1, value=6, label="Awesomeness")
    awesomeness
    ```
    {awesomeness}

    ```markdown
    Awesomeness<sup>2</sup> = {{awesomeness.value ** 2}}
    ```
    Awesomeness<sup>2</sup> = {awesomeness.value ** 2}

    """)


@app.cell(hide_code=True)
def _(approx_slope, built_the_chart):
    mo.output.append(mo.md("### Simple chart builder"))

    mo.output.append(approx_slope)

    _x = pl.arange(10, eager=True)
    _y = _x * approx_slope.value + pl.Series([random.random() * approx_slope.value - approx_slope.value / 2 for _ in _x])
    _df = pl.DataFrame({"x": _x, "y": _y})

    _chart = (
        alt.Chart(_df)
        .mark_line()
        .encode(
            x=alt.X(field='x', type='quantitative'),
            y=alt.Y(field='y', type='quantitative'),
            tooltip=[
                alt.Tooltip(field='x', format=',.0f'),
                alt.Tooltip(field='y', format=',.2f')
            ]
        )
        .properties(
            height=290,
            width='container',
            config={
                'axis': {
                    'grid': False
                }
            }
        )
    )

    if built_the_chart.value:
        mo.output.append(mo.hstack([_df, mo.ui.altair_chart(_chart)], widths=[0, 1]))
    else:
        mo.output.append(_df)
    mo.output.append(built_the_chart)


@app.cell(hide_code=True)
def _():
    mo.md(r"""
    ### HTML export
    """)


@app.cell(hide_code=True)
def _():
    mo.md(r"""
    ### Two settings recommendations

    ![how to find Marimo’s “user settings”](public/marimo-find-user-settings.png)

    <div style="display: flex; flex-flow: row; max-width: 100%">
    <img src="public/marimo-disable-ai.png" alt="turning off all AI functionality" style="flex: 1 1 0; min-width: 0">
    <img src="public/marimo-dark-mode.png" alt="turning on dark mode" style="flex: 1 1 0; min-width: 0">
    </div>
    """)


@app.cell(hide_code=True)
def _():
    mo.md(r"""
    # Notebooks repository

    https://github.com/mbta/notebooks
    """)


@app.cell(hide_code=True)
def _():
    mo.md(r"""
    ![Final Fantasy XIV logo](public/ffxiv.png)
    [![Final Fantasy XIV “Lamp Marimo” item](public/ffxiv-lamp-marimo.png)](https://ffxiv.consolegameswiki.com/wiki/Lamp_Marimo)
    """)


if __name__ == "__main__":
    app.run()
