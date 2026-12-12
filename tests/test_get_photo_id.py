import pytest
import numpy as np
from ISWiN.get_photo_id import get_photo_id

def smoke_test():
    """
    author: cbfried
    reviewer: adity03
    category: smoke test
    description: simple smoke test. if function runs, it passes"""
    latlist = [30.5,31]
    lonlist = [-100, -99.5]
    Yr_list = [2010]
    get_photo_id(latlist,lonlist,Yr_list)
    return

def incomplete_latitude():
    """
    author: cbfried
    reviewer: adity03
    category: edge test
    give only one latitude, make sure that error message is correct"""
    latlist = [30.5]
    lonlist = [-100, -99.5]
    Yr_list = [2010]
    with pytest.raises(ValueError, match="Latitude bounds must be two increasing values"):
        get_photo_id(latlist,lonlist,Yr_list)

    return

def iowa_1971():
    """
    author: cbfried
    reviewer: adity03
    category: one-shot test
    description: from the iNaturalist website search, we can find that there's only one observation from Iowa in 1971.
    One-shot test to see that we find that photo only and no others"""
    latlist = [42,42.5]
    lonlist = [-96.5,-95.5]
    Yr_list = [1971]
    id_list = get_photo_id(latlist,lonlist,Yr_list)
    np.testing.assert_allclose(len(id_list), 1.)
    np.testing.assert_allclose(id_list['obs_id'][0],30576050)
    return

def bigger_space_more_photos():
    """
    author: cbfried
    reviewer: adity03
    category: pattern test
    description: If you increase the spatial bounds, the number of photos in the list should strictly increase.
    Pattern test to ensure that this behavior is true in the function."""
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
    return