import pandas as pd

def build_expectation_query(
    technology_query,
    expectation_terms,
):
    expectation_group = " OR ".join(expectation_terms)

    combined_query = (
        f"({technology_query}) "
        f"AND ({expectation_group})"
    )

    print("\n--- EXPECTATION QUERY DEBUG ---")
    print(combined_query)
    print("--- END QUERY DEBUG ---\n")

    return combined_query

def calculate_monthly_attention(df):
    monthly = (
        df
        .set_index("date")
        .resample("ME")
        .agg({
            "count": "sum",
            "total_count": "sum",
        })
    )

    monthly["relative_attention"] = (
        monthly["count"] / monthly["total_count"]
    )

    monthly["growth_rate"] = (
        monthly["count"].pct_change() * 100
    )

    return monthly

def add_expectation_measure(
    monthly,
    expectation_df,
):
    expectation_monthly = (
        expectation_df
        .set_index("date")
        .resample("ME")["count"]
        .sum()
    )

    monthly = monthly.copy()

    monthly["expectation_count"] = (
        expectation_monthly.reindex(monthly.index)
    )

    monthly["expectation_rate"] = (
        monthly["expectation_count"]
        / monthly["count"]
        * 100
    )

    monthly["expectation_rate_3m"] = (
        monthly["expectation_count"].rolling(3).sum()
        / monthly["count"].rolling(3).sum()
        * 100
    )

    return monthly