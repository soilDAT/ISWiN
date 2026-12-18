import numpy as np
import pytest

from ISWiN.data_loader import load_data


def test_data_loader_smoke(tmp_path):
    """
    author: amysrude
    reviewer: lilaperkins
    category: smoke test.
    """
    latlist = [30.5, 31]
    lonlist = [-100, -99.5]
    Yr_list = [2018]
    load_data(latitude_range=latlist, longitude_range=lonlist, Yr_list=Yr_list, max_pages =11, data_dir=str(tmp_path))


def test_data_loader_edge_case(tmp_path):
    """
    author: amysrude
    reviewer: lilaperkins
    category: edge case
    description: this edge case actually specifically tests the photo_reshape() function, which is called through data_load.
        when arguments result in a photo_dir with no files, the photo_reshape() function should warn the user.
    """
    lat_range = [29,29.1]
    long_range = [-100,-99.99]
    Yr = [2024]
    with pytest.raises(LookupError, match = 'The input id_list is empty. get_photos requires that the id_list is not empty.'): # error message happens in get_photos
        load_data(lat_range,long_range,Yr, data_dir=str(tmp_path))

# TODO
# write edge test that only tests photo_reshape to hit Amy's error message there


def test_data_loader_one_shot(tmp_path):
    """
    author: amysrude
    reviewer: lilaperkins
    category: one shot test
    description: The correct_time array was manually computed for the specified ranges. 
        This test compares the output of the sort_time() function to make sure that it correctly sorts the dates in chronological order. 
    """
    lat_range = [29.02,29.07]
    long_range = [-100,-95]
    Yr = [2024]
    correct_time = np.array([18, 23, 25, 24, 22,  4,  5,  3,  6,  7,  9,  8, 10, 11, 13, 12, 14, 16, 15, 17,  2,  1,  0, 19,
        20, 29, 21, 37, 49, 26, 48, 47, 46, 45, 44, 43, 42, 41, 38, 39, 40, 34, 35, 33, 36, 32, 31, 30,
        28, 27])
    _, _, time_ind = load_data(lat_range, long_range, Yr, data_dir=str(tmp_path))
    
    np.testing.assert_allclose(time_ind, correct_time)
    
    
def tes_data_loader_pattern(tmp_path):
    """
    author: amysrude
    reviewer: lilaperkins
    category: pattern test
    description: as the longitude range grows, the len of images should grow until it saturates at 50*max_pages.
    """
    lat_range = [29.02,29.07]
    Yr = [2024]
    max_pages = 50
    len_image = []
    for max_long in [-99.9, -99.7, -99.5, -99]:
        long_range = [-100, max_long]
        image, _, _ = load_data(lat_range, long_range, Yr, max_pages = max_pages, data_dir=str(tmp_path)) 
        len_image.append(len(image))
        assert all(len_image[i] <= len_image[i + 1] for i in range(len(len_image) - 1)) and all(len_image <= (50*max_pages))

