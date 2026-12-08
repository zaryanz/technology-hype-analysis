import hashlib
import json
from pathlib import Path
import pandas as pd
from src.analysis import build_expectation_query

def make_cache_key(
    query,
    start_date,
    end_date,
    collection_ids,
    operation
):
    key = {
        "query": query,
        "start_date": str(start_date),
        "end_date": str(end_date),
        "collection_ids": collection_ids,
        "operation": operation,
    }

    key_string = json.dumps(key, sort_keys=True)

    return hashlib.md5(
        key_string.encode("utf-8")
    ).hexdigest()


def cached_story_count(
    mc_search,
    query,
    start_date,
    end_date,
    collection_ids,
    cache_dir
):
    cache_key = make_cache_key(
        query,
        start_date,
        end_date,
        collection_ids,
        "story_count"
    )

    cache_file = Path(cache_dir) / f"{cache_key}.json"

    if cache_file.exists():
        print("Loading story count from cache...")

        with open(cache_file, "r") as f:
            return json.load(f)

    print("Querying Media Cloud...")

    result = mc_search.story_count(
        query,
        start_date=start_date,
        end_date=end_date,
        collection_ids=collection_ids,
    )

    cache_file.parent.mkdir(parents=True, exist_ok=True)

    with open(cache_file, "w") as f:
        json.dump(result, f, indent=2)

    print("Saved story count to cache.")

    return result


def cached_story_count_over_time(
    mc_search,
    query,
    start_date,
    end_date,
    collection_ids,
    cache_dir
):
    cache_key = make_cache_key(
        query,
        start_date,
        end_date,
        collection_ids,
        "story_count_over_time"
    )

    cache_file = Path(cache_dir) / f"{cache_key}.json"

    if cache_file.exists():
        print("Loading timeline from cache...")

        with open(cache_file, "r") as f:
            return json.load(f)

    print("Querying Media Cloud...")

    result = mc_search.story_count_over_time(
        query,
        start_date=start_date,
        end_date=end_date,
        collection_ids=collection_ids,
    )

    cache_file.parent.mkdir(parents=True, exist_ok=True)

    with open(cache_file, "w") as f:
        json.dump(result, f, default=str, indent=2)

    print("Saved timeline to cache.")

    return result

def get_story_timeline(
    mc_search,
    query,
    start_date,
    end_date,
    collection_ids,
    cache_dir,
):
    result = cached_story_count_over_time(
        mc_search,
        query,
        start_date,
        end_date,
        collection_ids,
        cache_dir,
    )

    df = pd.DataFrame(result)
    df["date"] = pd.to_datetime(df["date"])

    return df

def get_expectation_timeline(
    mc_search,
    technology_query,
    expectation_terms,
    start_date,
    end_date,
    collection_ids,
    cache_dir,
):
    expectation_query = build_expectation_query(
        technology_query,
        expectation_terms,
    )

    print(f"\nTechnology query: {technology_query}")
    print(f"Final expectation query: {expectation_query}")
    print(f"Start date: {start_date}")
    print(f"End date: {end_date}")
    print(f"Collection IDs: {collection_ids}")

    result = cached_story_count_over_time(
        mc_search,
        expectation_query,
        start_date,
        end_date,
        collection_ids,
        cache_dir,
    )

    df = pd.DataFrame(result)
    df["date"] = pd.to_datetime(df["date"])

    return df