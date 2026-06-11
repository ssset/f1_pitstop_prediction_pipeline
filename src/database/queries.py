def get_fe_telemetry_query(table_name: str, is_train: bool) -> str:
    target_select = 'pit_next_lap,' if is_train else ''

    return f"""
    WITH ordered_telemetry AS (
    SELECT 
        id,
        driver,
        race,
        year,
        compound,
        lap_time_s as lap_time,
        position,
        lap_number,
        stint,
        tyre_life,
        race_progress,
        cumulative_degradation,
        pit_stop,
        {target_select}

        LAG(pit_stop, 1, 0) OVER (
            PARTITION BY race, year, driver
            ORDER BY lap_number
        ) as pitstop_previous_lag,

        lap_time_s - LAG(lap_time_s, 1, lap_time_s) OVER (
            PARTITION BY race, year, driver
            ORDER BY lap_number
        ) as laptime_self_lag
        FROM {table_name}
    )
    SELECT
        *,
        (race || '_' || year) as group_id
    FROM ordered_telemetry
    ORDER BY race, year, driver, lap_number

"""