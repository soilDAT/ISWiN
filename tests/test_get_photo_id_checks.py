import pytest

from ISWiN.get_photo_id import get_photo_id

def test_smoke():
    """
    author: adity03
    reviewer: cbfried
    category: smoke-test
    Description: Smoke test to make sure the function runs and returns observation and photo IDs

    """
    latitude_range = [47.6, 47.8]
    longitude_range = [-122.33, -122.30] 
    Yr_list = [2020]
    id_list = get_photo_id(latitude_range,longitude_range,Yr_list, max_pages=1)
    assert "obs_id" in id_list.columns
    assert "photo_id" in id_list.columns

    return


def test_one_shot():
    """
    author: adity03
    reviewer: cbfried
    category: one-shot test
    Description: One-shot test to check that a particular photo ID associated with an observation ID gives 
    the exact expected photo ID. The expected photo ID was verified by checking the observation on the iNaturalist website.
    
    """
    latitude_range = [47.6, 47.8]
    longitude_range = [-122.33, -122.30] 
    Yr_list = [2020]

    result = get_photo_id(latitude_range,longitude_range,Yr_list, max_pages=1)

    expected_photo_id = 770588666
    photo = result.loc[result["obs_id"] == 418263056, "photo_id"]
    assert not photo.empty
    actual_photo_id = photo.iloc[0]
    assert actual_photo_id == expected_photo_id

    return

def test_edge_test():
    """
    author: adity03
    reviewer: cbfried
    category: edge-test
    Description: Edge test to make sure an error is raised when the number of pages is less than one

    """
    with pytest.raises(ValueError, match="Number of pages must be greater than 0"):
        get_photo_id([47.6, 47.8],[-122.33, -122.30],[2020], max_pages=0)

    return


def test_pattern():
    """
    author: adity03
    reviewer: cbfried
    category: pattern-test
    Description: Pattern test to check that each search returns unique observation IDs
    
    """
    years = [2020, 2021, 2022]

    for year in years:
        id_list = get_photo_id([47.6, 47.8],[-122.33, -122.30],[year], max_pages=2)

        assert not id_list.empty
        assert id_list["obs_id"].is_unique
        
    return