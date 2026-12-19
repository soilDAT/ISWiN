
"""Tests for get_photo_id."""
import numpy as np
import pytest

from ISWiN.get_photo_id import get_photo_id

def test_smoke():
    """Smoke Test.

    author: cbfried
    reviewer: adity03
    category: smoke test
    description: simple smoke test. if function runs, it passes.
    """
    latlist = [30.5,31]
    lonlist = [-100, -99.5]
    Yr_list = [2010]
    get_photo_id(latlist,lonlist,Yr_list)

def test_incomplete_latitude():
    """Edge test.

    author: cbfried
    reviewer: adity03
    category: edge test
    give only one latitude, make sure that error message is correct.
    """
    latlist = [30.5]
    lonlist = [-100, -99.5]
    Yr_list = [2010]
    with pytest.raises(ValueError, match="Latitude bounds must be two increasing values"):
        get_photo_id(latlist,lonlist,Yr_list)


def test_texas_1971():
    """One-shot test.

    author: cbfried
    reviewer: adity03
    category: one-shot test
    description: from the iNaturalist website search, we can find that there's only one observation from Texas in 1971.
    One-shot test to see that we find that photo only and no others
    """
    latlist = [34.5,35]
    lonlist = [-102,-101]
    Yr_list = [1971]
    id_list = get_photo_id(latlist,lonlist,Yr_list)
    np.testing.assert_allclose(len(id_list), 1.)
    np.testing.assert_allclose(id_list['obs_id'][0],198292769)

def test_bigger_space_more_photos():
    """Pattern test.

    author: cbfried
    reviewer: adity03
    category: pattern test
    description: If you increase the spatial bounds, the number of photos in the list should strictly increase.
    Pattern test to ensure that this behavior is true in the function.
    """
    latlist = [30.5,31]
    Yr_list = [2010]
    lon_outer_list = np.linspace(-99.5,-98.5,20)
    length_list = []
    for i in range(20):
        lonlist = [-100,lon_outer_list[i]]
        id_list = get_photo_id(latlist,lonlist,Yr_list)
        length_list.append(len(id_list))
    
    # # of observations in smaller range strictly less than # of observations in larger range
    assert all(length_list[i] <= length_list[i + 1] for i in range(len(length_list) - 1))


def test_smoke2():
    """Smoke Test.

    author: adity03
    reviewer: cbfried
    category: smoke-test
    Description: Smoke test to make sure the function runs and returns observation and photo IDs.
    """
    latitude_range = [47.6, 47.8]
    longitude_range = [-122.33, -122.30] 
    Yr_list = [2020]
    id_list = get_photo_id(latitude_range,longitude_range,Yr_list, max_pages=1)
    assert "obs_id" in id_list.columns
    assert "photo_id" in id_list.columns



def test_one_shot():
    """One shot test.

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


def test_edge_test():
    """Edge test.

    author: adity03
    reviewer: cbfried
    category: edge-test
    Description: Edge test to make sure an error is raised when the number of pages is less than one.
    """
    with pytest.raises(ValueError, match="Number of pages must be greater than 0"):
        get_photo_id([47.6, 47.8],[-122.33, -122.30],[2020], max_pages=0)



def test_pattern():
    """Pattern test.

    author: adity03
    reviewer: cbfried
    category: pattern-test
    Description: Pattern test to check that each search returns unique observation IDs.
    """
    years = [2020, 2021, 2022]

    for year in years:
        id_list = get_photo_id([47.6, 47.8],[-122.33, -122.30],[year], max_pages=2)

        assert not id_list.empty
        assert id_list["obs_id"].is_unique
        
