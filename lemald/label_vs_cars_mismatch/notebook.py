import marimo

__generated_with = "0.26.1"
app = marimo.App(width="medium")


@app.cell
def _():
    import marimo as mo

    return (mo,)


@app.cell
def _(mo):
    _df = mo.sql(
        """
        INSTALL AWS;

        LOAD ICU;

        LOAD AWS;

        CREATE OR REPLACE SECRET secret (TYPE s3, PROVIDER credential_chain);

        ATTACH 's3://mbta-ctd-dataplatform-archive/lamp/catalog.db' AS lamp;
        """
    )


@app.cell
def _(mo):
    _df = mo.sql(
        f"""
        SELECT
            "vehicle_vehicle_label"[1:2] car_series,
            COUNT(*) count
        FROM
            lamp.main.read_ymd(
            	"RT_VEHICLE_POSITIONS", 
        		DATE '2026-11-18', 
        		DATE '2026-11-19'
            )
        WHERE
            "vehicle_vehicle_label" != "vehicle_multi_carriage_details"[1].label
            AND "vehicle_vehicle_id" LIKE 'R-%'
        GROUP BY
            "vehicle_vehicle_label"[1:2] 
        ORDER BY
            COUNT(*) DESC;
        """
    )


@app.cell
def _(mo):
    _df = mo.sql(
        f"""
        SELECT
            "vehicle_stop_id",
            COUNT(*) count
        FROM
            lamp.main.read_ymd(
            	"RT_VEHICLE_POSITIONS", 
        		DATE '2026-11-18', 
        		DATE '2026-11-19'
            )
        WHERE
            "vehicle_vehicle_label" != "vehicle_multi_carriage_details"[1].label
            AND "vehicle_vehicle_id" LIKE 'R-%'
        GROUP BY
            "vehicle_stop_id"
        ORDER BY
            COUNT(*) DESC;
        """
    )


@app.cell
def _(mo):
    _df = mo.sql(
        f"""
        SELECT
            "vehicle_stop_id",
            COUNT(*) count
        FROM
            lamp.main.read_ymd(
            	"RT_VEHICLE_POSITIONS", 
        		DATE '2026-11-18', 
        		DATE '2026-11-19'
            )
        WHERE
            "vehicle_vehicle_label" != "vehicle_multi_carriage_details"[1].label
            AND "vehicle_vehicle_id" LIKE 'O-%'
        GROUP BY
            "vehicle_stop_id"
        ORDER BY
            COUNT(*) DESC;
        """
    )


@app.cell
def _(mo):
    _df = mo.sql(
        f"""
        SELECT
            "vehicle_vehicle_id",
            COUNT(*) count
        FROM
            lamp.main.read_ymd(
            	"RT_VEHICLE_POSITIONS", 
        		DATE '2026-11-18', 
        		DATE '2026-11-19'
            )
        WHERE
            "vehicle_vehicle_label" != "vehicle_multi_carriage_details"[1].label
            AND "vehicle_vehicle_id" LIKE 'R-%'
        GROUP BY
        	"vehicle_vehicle_id"
        ORDER BY
        	COUNT(*) DESC
        """
    )


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    Splunk query to genrate the CSV for the below query:
    ```
    index="rtr-prod" updated_vehicle_from_heartbeat | rex field=consist "{.*, (?<consist_list>\[.*\])}" | table _time, vehicle_id, consist_list
    ```
    """)


@app.cell
def _(mo):
    _df = mo.sql(
        f"""

        CREATE OR REPLACE TABLE subwayside_consist AS SELECT _time AS time, vehicle_id, consist_list::JSON::VARCHAR[] AS consist FROM read_csv("/Users/emaldonado/Downloads/subwayside_consists_1118.csv");
        """
    )


@app.cell
def _(mo, subwayside_consist):
    _df = mo.sql(
        f"""
        SELECT * FROM subwayside_consist;
        """
    )


@app.cell
def _(mo, subwayside_consist):
    _df = mo.sql(
        f"""
        -- Find cases of disagreements between the vehicle label and the first element of the VP's
        -- consist that are NOT attributable to the most recent Subwayside consist for that vehicle.
        -- Limited to just 19xx cars as those are the only ones on the RL that get Subwayside data.
        SELECT
            rt_vehicle_positions.vehicle_vehicle_id,
            to_timestamp(rt_vehicle_positions.feed_timestamp),
            rt_vehicle_positions.vehicle_vehicle_label,
            rt_vehicle_positions.vehicle_multi_carriage_details[1].label AS vp_consist_lead_car,
            subwayside_consist.consist[1] AS subwayside_lead_car,
            subwayside_consist.time AS matched_time
        FROM
            lamp.main.read_ymd(
            	"RT_VEHICLE_POSITIONS", 
        		DATE '2026-11-18', 
        		DATE '2026-11-19'
            ) AS rt_vehicle_positions
        ASOF LEFT JOIN subwayside_consist
            ON subwayside_consist.vehicle_id = rt_vehicle_positions.vehicle_vehicle_id
            AND subwayside_consist.time <= to_timestamp(rt_vehicle_positions.feed_timestamp)
        WHERE
            "vehicle_vehicle_label" != "vehicle_multi_carriage_details"[1].label
            AND "vehicle_vehicle_label" LIKE '19%'
            AND "vehicle_vehicle_id" LIKE 'R-%'
        	AND subwayside_consist.consist[1] != rt_vehicle_positions.vehicle_multi_carriage_details[1].label
        """
    )


@app.cell
def _():
    return


if __name__ == "__main__":
    app.run()
