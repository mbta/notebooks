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
def _():
    return


if __name__ == "__main__":
    app.run()
