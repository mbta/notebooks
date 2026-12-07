import marimo

__generated_with = "0.24.0"
app = marimo.App(width="medium")


@app.cell
def _():
    import marimo as mo

    return (mo,)


@app.cell
def _(mo):
    _df = mo.sql(
        f"""
        INSTALL AWS;

        LOAD ICU;

        LOAD AWS;

        CREATE OR REPLACE SECRET secret (TYPE s3, PROVIDER credential_chain);

        ATTACH 's3://mbta-ctd-dataplatform-archive/lamp/catalog.db' AS lamp;
        """
    )
    return


@app.cell
def _(mo):
    _df = mo.sql(
        f"""
        CREATE TABLE hastus_trips AS SELECT * FROM READ_CSV('~/hack/2026-Fall-vehicle-v1/all_trips.txt');
        CREATE TABLE hastus_stop_times AS SELECT * FROM READ_CSV('~/hack/2026-Fall-vehicle-v1/all_stop_times.txt', sample_size=-1);
        """
    )
    return


@app.cell
def _():
    return


@app.cell
def _(hastus_stop_times, hastus_trips, mo):
    _df = mo.sql(
        f"""
        SELECT
            t.trip_id, shape_id, via_variant
        FROM
            hastus_trips t
        INNER JOIN hastus_stop_times stu ON stu.trip_id = t.trip_id
        WHERE
            route_id LIKE '714%' AND stu.stop_id = 12000;
        """
    )
    return


@app.cell
def _(mo):
    _df = mo.sql(
        f"""
        CREATE TABLE hastus_calendar AS SELECT * FROM read_csv('~/hack/2026-Fall-vehicle-v1/all_calendar.txt')
        """
    )
    return


@app.cell
def _(hastus_calendar, hastus_trips, mo):
    _df = mo.sql(
        f"""
        SELECT
            t.*
        from
            hastus_calendar c
            join hastus_trips t ON t.service_id = c.service_id
        WHERE
            c.service_id like 'BUS20264-sbc46w16%';
        """
    )
    return


@app.cell
def _(mo):
    _df = mo.sql(
        f"""
        SELECT * FROM lamp.main.gtfs_schedule_effective_timestamps WHERE rating_year = 2025
        """
    )
    return


@app.cell
def _(mo):
    _df = mo.sql(
        f"""
        SELECT
            *
        FROM
            read_parquet(
                'https://performancedata.mbta.com/lamp/gtfs_archive/2025/route_patterns.parquet'
            )
        WHERE route_pattern_id LIKE '%116%'
        """
    )
    return


@app.cell
def _():
    return


@app.cell
def _(hastus_stop_times, hastus_trips, mo):
    _df = mo.sql(
        f"""
        CREATE TABLE b11_stop_times AS SELECT
            *
        FROM
            hastus_trips t
        JOIN hastus_stop_times st
            ON t.trip_id = st.trip_id 
        WHERE
            service_id LIKE 'PRIV%b17%';
        """
    )
    return


@app.cell
def _(hastus_stop_times, hastus_trips, mo):
    _df = mo.sql(
        f"""
        CREATE TABLE f41_stop_times AS SELECT
            *
        FROM
            hastus_trips t
        JOIN hastus_stop_times st
            ON t.trip_id = st.trip_id 
        WHERE
            service_id LIKE 'PRIV%047%';
        """
    )
    return


@app.cell
def _(b11_stop_times, f41_stop_times, mo):
    _df = mo.sql(
        f"""
        SELECT
            bst.arrival_time barrival_time,
            fst.arrival_time farrival_time,
            bst.departure_time bdep_time,
            fst.departure_time fdep_time,
            bst.trip_id btrip_id,
            fst.trip_id ftrip_id,
            bst.stop_id bstop_id,
            fst.stop_id fstop_id,
            fst.route_id
        FROM
            b11_stop_times bst
            LEFT JOIN f41_stop_times fst ON bst.stop_id = fst.stop_id
            AND bst.stop_sequence = fst.stop_sequence
            AND bst.direction = fst.direction
            AND bst.arrival_time = fst.arrival_time
            AND bst.departure_time = fst.departure_time
        WHERE
            fst.trip_id IS NULL
        """
    )
    return


@app.cell
def _(mo):
    _df = mo.sql(
        f"""
        SELECT * FROM hastus_trips WHERE
        """
    )
    return


@app.cell
def _(hastus_trips, mo):
    _df = mo.sql(
        f"""
        SELECT DISTINCT route_id, trp_direction, via_variant, COUNT(*) FROM hastus_trips WHERE route_id LIKE '435-%' GROUP BY route_id, via_variant, trp_direction
        """
    )
    return


@app.cell
def _(hastus_trips_gl, mo):
    _df = mo.sql(
        f"""
        DROP TABLE hastus_trips_gl
        """
    )
    return


@app.cell
def _(mo):
    _df = mo.sql(
        f"""
         CREATE OR REPLACE TABLE hastus_stop_times_2 as SELECT * FROM read_csv('~/all_stop_times.txt');
         CREATE OR REPLACE TABLE hastus_stops_2 as SELECT * FROM read_csv('~/all_stops.txt');

        """
    )
    return


@app.cell
def _(mo):
    _df = mo.sql(
        f"""
        CREATE TABLE hastus_trips_gl as SELECT * FROM read_csv('~/all_trips.txt');
        """
    )
    return


@app.cell
def _(hastus_stop_times_2, hastus_stops_2, hastus_trips_gl, mo):
    _df = mo.sql(
        f"""
        SELECT COUNT(*), t.service_id, t.via_variant FROM hastus_stop_times_2 hst 
        JOIN hastus_stops_2 s ON hst.stop_id = s.stop_id
        JOIN hastus_trips_gl t ON hst.trip_id = t.trip_id
        WHERE hst.stop_id = 70202
        GROUP BY t.service_id, t.via_variant
        """
    )
    return


if __name__ == "__main__":
    app.run()
