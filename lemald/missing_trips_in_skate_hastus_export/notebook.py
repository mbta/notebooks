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
        CREATE TABLE gtfs_trips AS SELECT * FROM READ_CSV("/Users/emaldonado/gtfs/trips.txt", sample_size=-1)
        """
    )


@app.cell
def _(mo):
    _df = mo.sql(
        f"""
        CREATE TABLE hastus_trips AS SELECT * FROM READ_CSV("/Users/emaldonado/hastus/trips.csv", all_varchar=true, delim=";")
        """
    )


@app.cell
def _(gtfs_trips, hastus_trips, mo):
    _df = mo.sql(
        f"""
        SELECT trip_id FROM gtfs_trips WHERE service_id = 'BUS20264-hbc46f41-Weekday-02' AND trip_id NOT IN (SELECT trim(trip_id) FROM hastus_trips)
        """
    )


@app.cell
def _():
    return


if __name__ == "__main__":
    app.run()
