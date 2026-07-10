TRAIN_TELEMETRY_QUERY = """
    WITH ordered_telemetry AS (
        SELECT
            id, driver, year, race, compound,
            lap_time_s as lap_time, position, lap_number,
            stint, tyre_life, race_progress, cumulative_degradation,
            pit_stop,
            pit_next_lap,

            LAG(pit_stop, 1, 0) OVER (
                PARTITION BY race, year, driver
                ORDER BY lap_number
            ) as pitstop_previous_lag,

            lap_time_s - LAG(lap_time_s, 1, lap_time_s) OVER (
                PARTITION BY race, year, driver
                ORDER BY lap_number
                ) as laptime_self_lag
            FROM train_telemetry
        )
        SELECT
            *,
            (race || '_' || year) as group_id
        FROM ordered_telemetry
        ORDER BY race, year, driver, lap_number;
"""

TEST_TELEMETRY_QUERY = """
    WITH ordered_telemetry AS (
        SELECT
            id, driver, year, race, compound,
            lap_time_s as lap_time, position, lap_number,
            stint, tyre_life, race_progress, cumulative_degradation,
            pit_stop, 
            LAG(pit_stop, 1, 0) OVER (
                PARTITION BY race, year, driver
                ORDER BY lap_number
            ) as pitstop_previous_lag,

            lap_time_s - LAG(lap_time_s, 1, lap_time_s) OVER (
                PARTITION BY race, year, driver
                ORDER BY lap_number
            ) as laptime_self_lag
        FROM test_telemetry
    )
        SELECT 
            *,
            (race || '_' || year) as group_id
        FROM ordered_telemetry
        ORDER BY race, year, driver, lap_number;
"""


GET_ONLINE_CONTEXT_QUERY = """
WITH driver_history AS (
    SELECT
        id, driver, race, year, compound,
        lap_time_s as lap_time, position, lap_number,
        stint, tyre_life, race_progress, cumulative_degradation,
        pit_stop
    FROM train_telemetry
    WHERE driver = :driver
        AND race = :race
        AND year = :year
        AND lap_number <= :current_lap
    )
    SELECT
        *,
        (race || '_' || year) as group_id,
        LAG(pit_stop, 1, 0) OVER (
            ORDER BY lap_number ASC
        ) as pitstop_previous_lag,

        lap_time - LAG(lap_time, 1, lap_time) OVER (
            ORDER BY lap_number ASC
        ) as laptime_self_lag
    FROM driver_history
    ORDER BY lap_number ASC
"""