import marimo

__generated_with = "0.26.1"
app = marimo.App(
    width="medium",
    app_title="Data Investigations with Marimo",
    css_file="style.css",
)

with app.setup(hide_code=True):
    import random

    import altair as alt
    import marimo as mo
    import polars as pl
    import leafmap
    import geopandas as gpd
    import pandas as pd
    import duckdb

    from datetime import datetime, timezone, timedelta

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


@app.cell
def _():
    _df = mo.sql(
        f"""
        CREATE TABLE stops AS
        SELECT
            *
        FROM
            READ_PARQUET(
                'https://performancedata.mbta.com/lamp/gtfs_archive/2026/stops.parquet'
            );

        CREATE TABLE routes AS
        SELECT
            *
        FROM
            READ_PARQUET(
                'https://performancedata.mbta.com/lamp/gtfs_archive/2026/routes.parquet'
            );
        """,
        output=False
    )


@app.cell(hide_code=True)
def _(routes):
    environment_info = {"prod": {"trip_updates": "RT_TRIP_UPDATES", "vehicle_positions": "RT_VEHICLE_POSITIONS"}, "dev-green": {"trip_updates": "DEV_GREEN_RT_TRIP_UPDATES", "vehicle_positions": "RT_VEHICLE_POSITIONS"}}

    environment_ui = mo.ui.dropdown(['prod', 'dev-green'], label="LAMP Environment (bus / CR are prod only)", value="prod")
    yesterday = datetime.now() - timedelta(days=1)

    route_ids = [row[0] for row in duckdb.sql("SELECT DISTINCT route_id FROM routes WHERE route_desc != 'Rail Replacement Bus' AND route_id NOT LIKE 'Shuttle%' ORDER BY route_sort_order").fetchall()]

    date_ui = mo.ui.date(label="Service Date", value=yesterday.date())
    range = mo.ui.date_range()
    route_id_ui = mo.ui.dropdown([''] + route_ids, label="Route", value="Orange")
    vehicle_id_ui = mo.ui.text(label="Vehicle ID (blank for any)", value="")
    return (
        date_ui,
        environment_info,
        environment_ui,
        route_id_ui,
        vehicle_id_ui,
    )


@app.cell(hide_code=True)
def _(date_ui):
    time_ui = mo.ui.datetime(label="Time", value=datetime(day=date_ui.value.day, month=date_ui.value.month, year=date_ui.value.year, hour=12))
    seconds_slider = mo.ui.slider(start=0, stop=60, debounce=True, label="Minutes")
    return seconds_slider, time_ui


@app.cell(hide_code=True)
def _(
    date_ui,
    environment_info,
    environment_ui,
    route_id_ui,
    seconds_slider,
    stops,
    time_ui,
    vehicle_id_ui,
):
    vp_df = mo.sql(
        f"""
        CREATE OR REPLACE MACRO TO_HUMAN_TIME (unix_timestamp) AS TO_TIMESTAMP(unix_timestamp)::TIMESTAMPTZ AT TIME ZONE 'US/Eastern';

        WITH
            max_vehicle_time AS (
                SELECT
                    vehicle_vehicle_id vehicle_id,
                    TO_HUMAN_TIME (MAX(feed_timestamp)) max_feed_timestamp
                FROM
                    lamp.read_ymd (
                        "{environment_info[environment_ui.value]['vehicle_positions']}",
                        DATE('{datetime.strftime(date_ui.value, "%Y-%m-%d")}'),
                        DATE(
                            '{datetime.strftime(date_ui.value + timedelta(days=1), "%Y-%m-%d")}'
                        )
                    )
                WHERE
                    -- adds a ten second buffer on either side of each second
                    TO_HUMAN_TIME (feed_timestamp) BETWEEN TIMESTAMP '{time_ui.value}' + INTERVAL '{seconds_slider.value}' minutes - INTERVAL 1 MINUTE AND TIMESTAMP '{time_ui.value}' + INTERVAL '{seconds_slider.value}' MINUTES
                GROUP BY
                    vehicle_vehicle_id
            )
        SELECT
            vp.*,
            stop_name,
            TO_HUMAN_TIME (feed_timestamp) AS est_time
        FROM
            lamp.read_ymd (
                "{environment_info[environment_ui.value]['vehicle_positions']}",
                DATE('{datetime.strftime(date_ui.value, "%Y-%m-%d")}'),
                DATE(
                    '{datetime.strftime(date_ui.value + timedelta(days=1), "%Y-%m-%d")}'
                )
            ) vp
            JOIN max_vehicle_time mvt on mvt.vehicle_id = vp.vehicle_vehicle_id
            JOIN stops s ON s.stop_id = vp.vehicle_stop_id
        WHERE
            (
                LENGTH('{vehicle_id_ui.value}') == 0
                OR vp.vehicle_vehicle_id = '{vehicle_id_ui.value}'
            )
            AND (
                LENGTH('{route_id_ui.value}') == 0
                OR vp.vehicle_trip_route_id = '{route_id_ui.value}'
            )
            AND est_time = mvt.max_feed_timestamp;
        """,
        output=False
    )
    return (vp_df,)


@app.cell(hide_code=True)
def _(
    date_ui,
    environment_info,
    environment_ui,
    route_id_ui,
    seconds_slider,
    stops,
    time_ui,
    vehicle_id_ui,
):
    tu_df = mo.sql(
        f"""
        WITH
            max_trip_time AS (
                SELECT
                    trip_update_trip_trip_id trip_id,
                    TO_HUMAN_TIME (MAX(feed_timestamp)) max_feed_timestamp
                FROM
                    lamp.read_ymd (
                        "{environment_info[environment_ui.value]['trip_updates']}",
                        DATE('{datetime.strftime(date_ui.value, "%Y-%m-%d")}'),
                        DATE(
                            '{datetime.strftime(date_ui.value + timedelta(days=1), "%Y-%m-%d")}'
                        )
                    )
                WHERE
                    -- adds a ten second buffer on either side of each second
                    TO_HUMAN_TIME (feed_timestamp) BETWEEN TIMESTAMP '{time_ui.value}' + INTERVAL '{seconds_slider.value}' minutes - INTERVAL 1 MINUTE AND TIMESTAMP '{time_ui.value}' + INTERVAL '{seconds_slider.value}' MINUTES
                GROUP BY
                    trip_update_trip_trip_id
            )

        SELECT DISTINCT
            trip_update_vehicle_id vehicle_id,
            trip_update_trip_trip_id trip_id,
            trip_update_trip_direction_id direction_id,
            s.stop_name,
            ROUND((stop_time_update_arrival_time - tu.feed_timestamp) / 60, 2) arrival_mins,
            ROUND((stop_time_update_departure_time - tu.feed_timestamp) / 60, 2) departure_mins,
        FROM
            lamp.read_ymd (
                "{environment_info[environment_ui.value]['trip_updates']}",
                DATE('{datetime.strftime(date_ui.value, "%Y-%m-%d")}'),
                DATE(
                    '{datetime.strftime(date_ui.value + timedelta(days=1), "%Y-%m-%d")}'
                )
            ) tu
        JOIN max_trip_time mtt ON mtt.trip_id = tu.trip_update_trip_trip_id
        JOIN stops s ON s.stop_id = trip_update_stop_time_update_stop_id
        WHERE
            (
                LENGTH('{vehicle_id_ui.value}') == 0
                OR tu.trip_update_vehicle_id = '{vehicle_id_ui.value}'
            )
            AND (
                LENGTH('{route_id_ui.value}') == 0
                OR tu.trip_update_trip_route_id = '{route_id_ui.value}'
            )
        AND TO_HUMAN_TIME(tu.feed_timestamp) = max_feed_timestamp
        ORDER BY
            vehicle_id,
            arrival_mins,
            departure_mins,
            trip_update_trip_trip_id
        """,
        output=False
    )
    return (tu_df,)


@app.cell(hide_code=True)
def _(vp_df):
    plot_df = pd.DataFrame({'vehicle_id': vp_df['vehicle_vehicle_id'], 'direction_id': vp_df["vehicle_trip_direction_id"], 'trip': vp_df['vehicle_trip_trip_id'], 'stop': vp_df['stop_name'], 'status': vp_df['vehicle_current_status'], 'time': vp_df['est_time'], 'consist': vp_df["vehicle_vehicle_label"] })

    plot_df = plot_df.astype({'time': 'str'})

    gdf = gpd.GeoDataFrame(plot_df, geometry=gpd.points_from_xy(x=vp_df['vehicle_position_longitude'], y=vp_df['vehicle_position_latitude'], crs="EPSG:4326"))
    m = leafmap.Map(center=(42.361145, -71.057083), zoom=14, height="400px", max_zoom=13)
    m.add_tile_layer(url="https://cdn.mbta.com/osm_tiles/{z}/{x}/{y}.png", name="MassDOT", attribution="MassDOT")
    return gdf, m


@app.cell
def _(
    date_ui,
    environment_ui,
    gdf,
    m,
    route_id_ui,
    seconds_slider,
    time_ui,
    tu_df,
    vehicle_id_ui,
):
    if gdf.size != 0:    
        m.add_gdf(gdf, layer_name="vps")
    mo.vstack([mo.md("### GTFS-RT replay for all modes"), environment_ui, vehicle_id_ui, route_id_ui, date_ui, time_ui, seconds_slider, m, tu_df])


@app.cell
def _():
    mo.output.append(mo.md("### Pulling Splunk logs into Marimo"))

    mo.output.append(mo.md("Edit this cell..."))


@app.cell
def _():


    def workflow_json_to_df(json_file_name: str):
        ci_runs_df = pl.read_json(json_file_name)
        ci_runs_df = ci_runs_df.with_columns(pl.col("startedAt").str.to_datetime(time_zone="UTC").alias("start"), pl.col("updatedAt").str.to_datetime(time_zone="UTC").alias("end"))
        ci_runs_df = ci_runs_df.with_columns((pl.col("end") - pl.col("start")).dt.total_minutes().alias("time_elapsed"))
        # filter outliers
        ci_runs_df = ci_runs_df.filter(pl.col("time_elapsed") <= 120)
        ci_runs_df = ci_runs_df.filter(pl.col("start").dt.year() >= 2025)

        return ci_runs_df

    ci_runs_df = workflow_json_to_df("./ci_runs.json")

    chart = alt.Chart(ci_runs_df).mark_line().encode(x="start", y="time_elapsed")
    chart = chart + chart.transform_window(
        rolling_mean='mean(time_elapsed)',
        frame=[-15, 15]
    ).mark_line(color="red").encode(x="start", y="rolling_mean:Q")

    base = alt.Chart(ci_runs_df).encode(
            theta=alt.Theta("count():Q",stack=True),
            color=alt.Color("conclusion:N",
                            legend=alt.Legend(title=None,
                                              orient="none",
                                              direction="horizontal",legendX=-10,legendY=-30),
            )
        ).properties(
            title=alt.Title(text="gtfs_creator CI runs by result",offset=10),
            height=200,
        )

    pie = base.mark_arc(outerRadius=80)
    text = base.mark_text(
                radius=100, 
                size=10,
                align="center",
            ).transform_aggregate(
                count="count():Q",
                groupby=['conclusion']
            ).transform_joinaggregate(
                total_conclusion='sum(count)',
            ).transform_calculate(
                perc="datum.count / datum.total_conclusion",
            ).encode(
                text=alt.Text("perc:Q",format=".2%",),
                color=alt.value("#605E5C"),
                tooltip=alt.Text("count:Q"),
            )
    pie_chart = pie + text

    mo.vstack([mo.md("""

    ### Using Marimo to investigate GitHub actions runtime

    * Command to pull CI runs:

        ```bash
        ❯ gh run list --workflow .github/workflows/ci.yml \\
                      --repo mbta/gtfs_creator \\
                      --json startedAt,updatedAt \\
                      --status success \\
                      --limit 10000 \\
                      --created "2025-06-01..2025-12-12" > ci_runs.json
    
    
        ```
    * We used this data to justify a significant time investment in our product roadmap to improve the runtime / reliability of `gtfs_creator`!

    """),
    mo.hstack([mo.ui.altair_chart(chart), mo.ui.altair_chart(pie_chart)]), ci_runs_df])


    return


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
