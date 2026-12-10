import marimo

__generated_with = "0.25.2"
app = marimo.App(width="medium")

with app.setup(hide_code=True):
    import datetime
    import math

    import altair as alt
    import marimo as mo
    import polars as pl

    mo.sql("""
    INSTALL AWS;

    LOAD ICU;

    LOAD AWS;

    CREATE OR REPLACE SECRET secret (TYPE s3, PROVIDER credential_chain);

    ATTACH 's3://mbta-ctd-dataplatform-archive/lamp/catalog.db' AS lamp;
    """, output=False)


@app.cell(hide_code=True)
def _():
    mo.md(r"""
    ## Inputs
    """)
    return


@app.cell(hide_code=True)
def _():
    def _():
        today = datetime.date.today()
        this_month_start = today.replace(day=1)
        last_month_end = this_month_start - datetime.timedelta(days=1)
        last_month_start = last_month_end.replace(day=1)

        date_range = mo.ui.date_range(
            start=datetime.date(2026, 11, 1),
            stop=today,
            value=(last_month_start, last_month_end),
            label="Dates to Evaluate",
        )
        return date_range

    date_range = _()
    date_range
    return (date_range,)


@app.cell(hide_code=True)
def _(date_range):
    start_date, _last_date = date_range.value
    assert start_date.year == _last_date.year
    end_date = _last_date + datetime.timedelta(days=1)
    return end_date, start_date


@app.cell(hide_code=True)
def _():
    mo.md(r"""
    ## Abstractions
    """)
    return


@app.cell(hide_code=True)
def _():
    _df = mo.sql(
        f"""
        CREATE OR REPLACE MACRO total_seconds (i INTERVAL) AS hour(i) * 60 * 60 + minute(i) * 60 + second(i);
        """,
        output=False
    )
    return


@app.cell(hide_code=True)
def _():
    _df = mo.sql(
        f"""
        CREATE OR REPLACE MACRO parse_gtfs_time (t TEXT) AS INTERVAL(SUBSTRING(t, 1, 2)) HOURS + INTERVAL(SUBSTRING(t, 4, 2)) MINUTES + INTERVAL(SUBSTRING(t, 7, 2)) SECONDS;
        """,
        output=False
    )
    return


@app.cell(hide_code=True)
def _(end_date, start_date):
    _df = mo.sql(
        f"""
        CREATE OR REPLACE VIEW trip_predictions AS
        SELECT
            STRPTIME(trip_update_trip_start_date::TEXT, '%Y%m%d') AS service_date,
            trip_update_trip_trip_id AS trip_id,
            trip_update_vehicle_id AS vehicle_id,
            trip_update_trip_route_id AS route_id,
            trip_update_stop_time_update_stop_sequence AS stop_sequence,
            trip_update_stop_time_update_stop_id AS stop_id,
            trip_update_stop_time_update_boarding_status AS status,
            to_timestamp(stop_time_update_arrival_time) AS arrival_time,
            to_timestamp(stop_time_update_departure_time) AS departure_time,
            to_timestamp(trip_update_timestamp) AS trip_timestamp,
            to_timestamp(feed_timestamp) AS feed_timestamp
        FROM
            lamp.read_ymd (
                "RT_TRIP_UPDATES",
                DATE '{start_date}',
                DATE '{end_date}'
            )
        WHERE
            trip_update_trip_revenue = True
            AND trip_update_stop_time_update_schedule_relationship IS NULL
            AND route_id LIKE 'CR-%';


        SELECT * FROM trip_predictions limit 10
        """
    )
    return


@app.cell(hide_code=True)
def _(end_date, start_date):
    _df = mo.sql(
        f"""
        CREATE OR REPLACE TABLE routes AS
        SELECT
            *
        FROM
            READ_PARQUET(
                'https://performancedata.mbta.com/lamp/gtfs_archive/{start_date.year}/routes.parquet'
            )
        WHERE
            gtfs_active_date <= STRFTIME('{start_date}'::date, '%Y%m%d')::int
            AND gtfs_end_date >= STRFTIME('{end_date}'::date, '%Y%m%d')::int
            AND route_type = 2
            AND route_id NOT LIKE 'Shuttle%';

        SELECT * FROM routes
        """
    )
    return


@app.cell(hide_code=True)
def _(end_date, routes, start_date):
    _df = mo.sql(
        f"""
        CREATE OR REPLACE TABLE trips AS
        SELECT
            *
        FROM
            READ_PARQUET(
                'https://performancedata.mbta.com/lamp/gtfs_archive/{start_date.year}/trips.parquet'
            )
        WHERE
            gtfs_active_date <= STRFTIME('{start_date}'::date, '%Y%m%d')::int
            AND gtfs_end_date >= STRFTIME('{end_date}'::date, '%Y%m%d')::int
            AND route_id IN (SELECT route_id FROM routes)
            	AND direction_id = 0
            ;

        SELECT * FROM trips LIMIT 10
        """
    )
    return


@app.cell(hide_code=True)
def _(end_date, start_date, trips):
    _df = mo.sql(
        f"""
        CREATE OR REPLACE TABLE stop_times AS
        SELECT
            *
        FROM
            READ_PARQUET(
                'https://performancedata.mbta.com/lamp/gtfs_archive/{start_date.year}/stop_times.parquet'
            )
        WHERE
            gtfs_active_date <= STRFTIME('{start_date}'::date, '%Y%m%d')::int
            AND gtfs_end_date >= STRFTIME('{end_date}'::date, '%Y%m%d')::int
            AND trip_id IN (SELECT trip_id FROM trips);

        SELECT * FROM stop_times limit 10
        """
    )
    return


@app.cell(hide_code=True)
def _(end_date, start_date, trips):
    _df = mo.sql(
        f"""
        CREATE OR REPLACE TABLE service_dates AS
        SELECT
            service_id,
            range::DATE AS service_date,
        FROM
            READ_PARQUET(
                'https://performancedata.mbta.com/lamp/gtfs_archive/{start_date.year}/calendar.parquet'
            ) AS calendar
            CROSS JOIN range(
                STRPTIME(start_date::TEXT, '%Y%m%d')::DATE,
                STRPTIME(end_date::TEXT, '%Y%m%d')::DATE,
                INTERVAL '1' DAY
            )
        WHERE
            service_date >= DATE '{start_date}'
            AND service_date < DATE '{end_date}'
            AND STRPTIME(gtfs_active_date::TEXT, '%Y%m%d')::DATE <= service_date
            AND STRPTIME(gtfs_end_date::TEXT, '%Y%m%d')::DATE >= service_date
            AND service_id IN (
                SELECT
                    service_id
                FROM
                    trips
            )
            AND (
                CASE
                    WHEN dayname(range) = 'Sunday' THEN sunday
                    WHEN dayname(range) = 'Monday' THEN monday
                    WHEN dayname(range) = 'Tuesday' THEN tuesday
                    WHEN dayname(range) = 'Wednesday' THEN wednesday
                    WHEN dayname(range) = 'Thursday' THEN thursday
                    WHEN dayname(range) = 'Friday' THEN friday
                    WHEN dayname(range) = 'Saturday' THEN saturday
                END
            ) = 1
        EXCEPT
        SELECT
            service_id,
            STRPTIME(date::TEXT, '%Y%m%d')::DATE AS service_date
        FROM
            'https://performancedata.mbta.com/lamp/gtfs_archive/{start_date.year}/calendar_dates.parquet'
        WHERE
            exception_type = 2
            AND gtfs_active_date <= date
            AND gtfs_end_date >= date
            AND service_date >= DATE '{start_date}'
            AND service_date < DATE '{end_date}'
        UNION
        SELECT
            service_id,
            STRPTIME(date::TEXT, '%Y%m%d')::DATE AS service_date
        FROM
            'https://performancedata.mbta.com/lamp/gtfs_archive/{start_date.year}/calendar_dates.parquet'
        WHERE
            exception_type = 1
            AND gtfs_active_date <= date
            AND gtfs_end_date >= date
            AND service_date >= DATE '{start_date}'
            AND service_date < DATE '{end_date}';

        SELECT * FROM service_dates 
        """
    )
    return


@app.cell(hide_code=True)
def _(routes, service_dates, stop_times, trips):
    _df = mo.sql(
        f"""
        CREATE OR REPLACE TABLE scheduled_times AS
        SELECT
            service_date,
            arg_min(routes.route_id, coalesce(arrival_time, departure_time)) AS route_id,
            arg_min(
                route_short_name,
                coalesce(arrival_time, departure_time)
            ) AS route_short_name,
            arg_min(
                stop_times.trip_id,
                coalesce(arrival_time, departure_time)
            ) AS trip_id,
            service_date::TIMESTAMP AT TIME ZONE 'America/New_York' + parse_gtfs_time (max(coalesce(arrival_time, departure_time))) AS scheduled_stop_time,
            arg_min(stop_id, coalesce(arrival_time, departure_time)) AS stop_id,
            arg_min(
                stop_sequence,
                coalesce(arrival_time, departure_time)
            ) AS stop_sequence,
        FROM
            trips
            NATURAL JOIN service_dates
            JOIN stop_times ON trips.trip_id = stop_times.trip_id
            JOIN routes ON trips.route_id = routes.route_id
            AND STRFTIME(service_date, '%Y%m%d')::int >= routes.gtfs_active_date
            AND STRFTIME(service_date, '%Y%m%d')::int <= routes.gtfs_end_date
        GROUP BY
            service_date, routes.route_id, stop_times.trip_id, stop_id;

        SELECT * FROM scheduled_times ORDER BY service_date, route_id, trip_id, stop_sequence LIMIT 100
        """
    )
    return


@app.cell
def _(trip_predictions):
    _df = mo.sql(
        f"""
        CREATE OR REPLACE TABLE first_predictions AS

        SELECT service_date, trip_id, stop_sequence, MIN(feed_timestamp) as min_feed_timestamp,  MIN(CASE WHEN status IS  NULL THEN feed_timestamp END) as min_feed_timestamp_non_status FROM trip_predictions 
        GROUP BY service_date, trip_id, stop_sequence;

        SELECT * FROM first_predictions LIMIT 10

        """
    )
    return


@app.cell
def _(trip_predictions):
    _df = mo.sql(
        f"""
        CREATE OR REPLACE TABLE delay_predictions AS 

        SELECT service_date, trip_id, stop_sequence, MIN(feed_timestamp) as first_delay, MAX(feed_timestamp) as last_delay FROM trip_predictions  WHERE trip_predictions.status == 'Delayed'
        GROUP BY service_date, trip_id, stop_sequence;

        SELECT * FROM delay_predictions LIMIT 10
        """
    )
    return


@app.cell(hide_code=True)
def _(delay_predictions, first_predictions, scheduled_times):
    _df = mo.sql(
        f"""
        CREATE OR REPLACE TABLE schedules_and_predictions AS
        SELECT
            scheduled_times.*,
            first_predictions.min_feed_timestamp,
            first_predictions.min_feed_timestamp_non_status,
            delay_predictions.first_delay, 
            delay_predictions.last_delay,
            total_seconds (
                min_feed_timestamp - scheduled_stop_time 
            ) / 60.0 AS how_long_in_feed_before_scheduled_stop_time,
            how_long_in_feed_before_scheduled_stop_time IS NOT NULL AND how_long_in_feed_before_scheduled_stop_time <=0  AS in_feed_before_scheduled


        FROM
            scheduled_times
            LEFT JOIN  first_predictions USING (service_date, trip_id, stop_sequence)
        	LEFT JOIN  delay_predictions USING (service_date, trip_id, stop_sequence);
        """
    )
    return


@app.cell(hide_code=True)
def _(schedules_and_predictions):
    schedules_and_predictions_analysis_data = mo.sql(
        f"""
        SELECT * FROM schedules_and_predictions
        """
    )
    return (schedules_and_predictions_analysis_data,)


@app.cell(hide_code=True)
def _():
    mo.md(r"""
    ###Double checking individual trips
    """)
    return


@app.cell
def _(end_date, start_date):
    _df = mo.sql(
        f"""
        SELECT
            STRPTIME(trip_update_trip_start_date::TEXT, '%Y%m%d') AS service_date,
            trip_update_trip_trip_id AS trip_id,
            trip_update_vehicle_id AS vehicle_id,
            trip_update_trip_route_id AS route_id,
            trip_update_stop_time_update_stop_sequence AS stop_sequence,
            trip_update_stop_time_update_stop_id AS stop_id,
            trip_update_stop_time_update_boarding_status AS status,
            to_timestamp(stop_time_update_arrival_time) AS arrival_time,
            to_timestamp(stop_time_update_departure_time) AS departure_time,
            to_timestamp(trip_update_timestamp) AS trip_timestamp,
            to_timestamp(feed_timestamp) AS feed_timestamp
        FROM
            lamp.read_ymd (
                "RT_TRIP_UPDATES",
                DATE '{start_date}',
                DATE '{end_date}'
            )
        WHERE
            trip_update_trip_trip_id = 'NorthFall26WKDYBase-882120-2305'
            AND service_date = DATE('2026-11-19')
            ORDER BY stop_sequence, feed_timestamp asc;
        """
    )
    return


@app.cell
def _(routes, service_dates, stop_times, trips):
    _df = mo.sql(
        f"""
        SELECT
            service_date,
            arg_min(routes.route_id, coalesce(arrival_time, departure_time)) AS route_id,
            arg_min(
                route_short_name,
                coalesce(arrival_time, departure_time)
            ) AS route_short_name,
            arg_min(
                stop_times.trip_id,
                coalesce(arrival_time, departure_time)
            ) AS trip_id,
            service_date::TIMESTAMP AT TIME ZONE 'America/New_York' + parse_gtfs_time (max(coalesce(arrival_time, departure_time))) AS scheduled_stop_time,
            arg_min(stop_id, coalesce(arrival_time, departure_time)) AS stop_id,
            arg_min(
                stop_sequence,
                coalesce(arrival_time, departure_time)
            ) AS stop_sequence,
        FROM
            trips
            NATURAL JOIN service_dates
            JOIN stop_times ON trips.trip_id = stop_times.trip_id
            JOIN routes ON trips.route_id = routes.route_id
            AND STRFTIME(service_date, '%Y%m%d')::int >= routes.gtfs_active_date
            AND STRFTIME(service_date, '%Y%m%d')::int <= routes.gtfs_end_date
            WHERE trips.trip_id = 'NorthFall26WKDYBase-882120-2305'
            AND service_date = DATE('2026-11-19')
            AND stop_times.stop_sequence = 10
        GROUP BY
            service_date, routes.route_id, stop_times.trip_id, stop_id;
        ;
        """
    )
    return


@app.cell(hide_code=True)
def _():
    mo.md(r"""
    ## Outputs
    """)
    return


@app.cell(hide_code=True)
def _(date_range):
    mo.md(rf"""
    Dates Evaluated: {date_range.value[0]} to {date_range.value[1]}
    """)
    return


@app.cell(hide_code=True)
def _(schedules_and_predictions_analysis_data):
    _df = (
        schedules_and_predictions_analysis_data
        .group_by(
            pl.col("in_feed_before_scheduled")
            .alias("In feed before scheduled")
        )
        .agg(pl.len().alias("Count"))
    )
    _chart = (
        alt.Chart(_df)
        .mark_arc()
        .encode(
            color=alt.Color(field="In feed before scheduled", type='nominal'),
            theta=alt.Theta(field="Count", type="quantitative"),
            tooltip=[
                alt.Tooltip(field="In feed before scheduled"),
                alt.Tooltip(field="Count"),
                alt.Tooltip(field="Percent", format=".1%"),
            ],
        )
        .transform_joinaggregate(total="sum(Count)")
        .transform_calculate(Percent=alt.datum.Count / alt.datum.total)
        .properties(
            height=400, width="container", config={"axis": {"grid": False}}
        )
    )
    _chart
    return


@app.cell(hide_code=True)
def _(schedules_and_predictions_analysis_data):
    _df = (
        schedules_and_predictions_analysis_data.group_by(
            pl.col("route_id"),
        )
        .agg(
            total=pl.len(),
            in_feed_before_scheduled=pl.col("in_feed_before_scheduled").sum(),
        )
        .with_columns(
            in_feed_after_scheduled=pl.col("total")
            - pl.col("in_feed_before_scheduled"),
            proportion_after_scheduled=(
                pl.col("total") - pl.col("in_feed_before_scheduled")
            )
            / pl.col("total"),
        )
    )
    mo.output.append(
        alt.Chart(_df)
        .mark_bar()
        .encode(
            x=alt.X(
                field="route_id",
                type="nominal",
                sort=None,
                title="Route",
            ),
            y=alt.Y(
                field="proportion_after_scheduled",
                type="quantitative",
                title="Proportion of stop times with a prediction first occurring after the scheduled departure time",
            ),
            tooltip=[
                alt.Tooltip(field="route_id"),
                alt.Tooltip(field="proportion_after_scheduled", format=".1%"),
                alt.Tooltip(field="in_feed_before_scheduled"),
            ],
        )
        .properties(
            height=400,
            width=1800,
            title="Relative prevalence of predictions first appearing after scheduled departure",
        )
    )
    mo.output.append(
        alt.Chart(_df)
        .mark_arc()
        .encode(
            color=alt.Color(
                field="route_id", type="nominal", sort=None
            ),
            theta=alt.Theta(
                field="in_feed_after_scheduled", type="quantitative"
            ),
            tooltip=[
                alt.Tooltip(field="route_id"),
                alt.Tooltip(field="in_feed_after_scheduled"),
            ],
        )
        .properties(
            height=400,
            width="container",
            config={"axis": {"grid": False}},
            title="Absolute prevalence of predictions first appearing after scheduled departure",
        )
    )
    return


@app.cell(hide_code=True)
def _(block_start_analysis_data):
    _col = block_start_analysis_data[
        "first_with_vehicle_minutes_before_block_start"
    ]
    _df = _col.hist(
        bins=[
            float(x)
            for x in range(
                int(_col.floor().min()), int(_col.ceil().max()) + 1, 1
            )
        ]
    )
    _chart = (
        alt.Chart(_df)
        .mark_bar()
        .encode(
            x=alt.X(
                field="breakpoint",
                type="quantitative",
                title="Minutes before block start that vehicle was assigned (negative values denote vehicle assigned only after scheduled block start)",
                sort="descending",
            ),
            y=alt.Y(field="count", type="quantitative", title="Trips"),
            tooltip=[
                alt.Tooltip(
                    field="category",
                    title="Minutes before block start that vehicle was assigned",
                ),
                alt.Tooltip(field="count", title="Trips"),
            ],
        )
        .properties(
            height=400, width="container", config={"axis": {"grid": False}}
        )
    )
    _chart
    return


@app.cell(hide_code=True)
def _(block_start_analysis_data):
    _col = block_start_analysis_data["minutes_of_predictions_with_no_vehicle_ever_assigned"]
    _df = _col.hist(bins=[float(x) for x in range(int(_col.floor().min()), int(_col.ceil().max()) + 1, 1)])
    _chart = (
        alt.Chart(_df)
        .mark_bar()
        .encode(
            x=alt.X(
                field="breakpoint",
                type="quantitative",
                title="Minutes of predictions where no vehicle was ever later assigned"
            ),
            y=alt.Y(field="count", type="quantitative", title="Trips"),
            tooltip=[
                alt.Tooltip(
                    field="category",
                    title="Minutes of predictions where no vehicle was ever later assigned"
                ),
                alt.Tooltip(field="count", title="Trips"),
            ],
        )
        .properties(
            height=400, width="container", config={"axis": {"grid": True}}
        )
    )
    _chart
    return


@app.cell(hide_code=True)
def _(block_start_analysis_data):
    _df = (
        block_start_analysis_data.filter(
            pl.col("route_id").is_in(("712", "713", "714", "716")).not_()
        )
        .group_by(
            pl.col("first_prediction_with_vehicle")
            .is_null()
            .not_()
            .alias("Ever gets vehicle assigned")
        )
        .agg(pl.len().alias("Trips"))
    )
    _chart = (
        alt.Chart(_df)
        .mark_arc()
        .encode(
            color=alt.Color(
                field="Ever gets vehicle assigned", type="nominal"
            ),
            theta=alt.Theta(field="Trips", type="quantitative"),
            tooltip=[
                alt.Tooltip(field="Ever gets vehicle assigned"),
                alt.Tooltip(field="Trips"),
                alt.Tooltip(field="Percent", format=".1%"),
            ],
        )
        .transform_joinaggregate(total="sum(Trips)")
        .transform_calculate(Percent=alt.datum.Trips / alt.datum.total)
        .properties(
            height=400, width="container", config={"axis": {"grid": False}}
        )
    )
    _chart
    return


@app.cell(hide_code=True)
def _(block_start_analysis_data):
    _col = block_start_analysis_data.filter(
        pl.col("route_id").is_in(("712", "713", "714", "716")).not_()
    )["minutes_of_predictions_with_no_vehicle_ever_assigned"]
    _df = _col.hist(
        bins=[
            float(x)
            for x in range(
                int(_col.floor().min()), int(_col.ceil().max()) + 1, 1
            )
        ]
    )
    _chart = (
        alt.Chart(_df)
        .mark_bar()
        .encode(
            x=alt.X(
                field="breakpoint",
                type="quantitative",
                title="Minutes of predictions where no vehicle was ever later assigned",
            ),
            y=alt.Y(field="count", type="quantitative", title="Trips"),
            tooltip=[
                alt.Tooltip(
                    field="category",
                    title="Minutes of predictions where no vehicle was ever later assigned",
                ),
                alt.Tooltip(field="count", title="Trips"),
            ],
        )
        .properties(
            height=400, width="container", config={"axis": {"grid": True}}
        )
    )
    _chart
    return


@app.cell(hide_code=True)
def _():
    mo.md(r"""
    ### those analyses but only the contracted 712–716
    """)
    return


@app.cell(hide_code=True)
def _(block_start_analysis_data):
    _df = (
        block_start_analysis_data.filter(
            pl.col("route_id").is_in(("712", "713", "714", "716"))
        )
        .group_by(
            pl.col("first_prediction_with_vehicle")
            .is_null()
            .not_()
            .alias("Ever gets vehicle assigned")
        )
        .agg(pl.len().alias("Trips"))
    )
    _chart = (
        alt.Chart(_df)
        .mark_arc()
        .encode(
            color=alt.Color(
                field="Ever gets vehicle assigned", type="nominal"
            ),
            theta=alt.Theta(field="Trips", type="quantitative"),
            tooltip=[
                alt.Tooltip(field="Ever gets vehicle assigned"),
                alt.Tooltip(field="Trips"),
                alt.Tooltip(field="Percent", format=".1%"),
            ],
        )
        .transform_joinaggregate(total="sum(Trips)")
        .transform_calculate(Percent=alt.datum.Trips / alt.datum.total)
        .properties(
            height=400, width="container", config={"axis": {"grid": False}}
        )
    )
    _chart
    return


@app.cell(hide_code=True)
def _(block_start_analysis_data):
    _col = block_start_analysis_data.filter(
        pl.col("route_id").is_in(("712", "713", "714", "716"))
    )["minutes_of_predictions_with_no_vehicle_ever_assigned"]
    _df = _col.hist(
        bins=[
            float(x)
            for x in range(
                int(_col.floor().min()), int(_col.ceil().max()) + 1, 1
            )
        ]
    )
    _chart = (
        alt.Chart(_df)
        .mark_bar()
        .encode(
            x=alt.X(
                field="breakpoint",
                type="quantitative",
                title="Minutes of predictions where no vehicle was ever later assigned",
            ),
            y=alt.Y(field="count", type="quantitative", title="Trips"),
            tooltip=[
                alt.Tooltip(
                    field="category",
                    title="Minutes of predictions where no vehicle was ever later assigned",
                ),
                alt.Tooltip(field="count", title="Trips"),
            ],
        )
        .properties(
            height=400, width="container", config={"axis": {"grid": True}}
        )
    )
    _chart
    return


if __name__ == "__main__":
    app.run()
