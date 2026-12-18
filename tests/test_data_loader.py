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
    load_data(latitude_range=latlist, longitude_range=lonlist, Yr_list=Yr_list, max_pages = 1, data_dir=str(tmp_path))


# def test_data_loader_edge_case(tmp_path):
#     """
#     author: amysrude
#     reviewer: lilaperkins
#     category: edge case
    
#     description: this edge case actually specifically tests the sort_photos() function, which is called through load_data.
#         When there are no photos for a specific month, the function sort_photos should warn the user.
#     """
#     lat_range = [29,29.5]
#     long_range = [-100,-99]
#     Yr = [2024]
#     with pytest.raises(Warning, match = 'The dataset contains no photos for this month'): # error message happens in sort_photos
#         load_data(lat_range,long_range,Yr, data_dir=str(tmp_path))


# def test_data_loader_one_shot(tmp_path):
#     """
#     author: amysrude
#     reviewer: lilaperkins
#     category: one shot test
#     description: The correct_time array was manually computed for the specified ranges. 
#         This test compares the output of the sort_time() function to make sure that it correctly sorts the dates in chronological order. 
#     """
#     lat_range = [36,37]
#     long_range = [-98,-97]
#     Yr = [2024]
#     correct_num = 50
#     _, cnn_data = load_data(lat_range, long_range, Yr, max_pages=1, data_dir=str(tmp_path))
#     count = cnn_data['n_train'] + cnn_data['n_test']
#     np.testing.assert_allclose(count, correct_num)
    
    
# def test_data_loader_pattern(tmp_path):
#     """
#     author: amysrude
#     reviewer: lilaperkins
#     category: pattern test
#     description: as the longitude range grows, the len of images should grow until it saturates at 50*max_pages.
#     """
#     lat_range = [29.02,29.07]
#     Yr = [2024]
#     max_pages = 50
#     len_image = []
#     for max_long in [-99.9, -99.7, -99.5, -99]:
#         long_range = [-100, max_long]
#         image, _, _ = load_data(lat_range, long_range, Yr, max_pages = max_pages, data_dir=str(tmp_path)) 
#         len_image.append(len(image))
#         assert all(len_image[i] <= len_image[i + 1] for i in range(len(len_image) - 1)) and all(len_image <= (50*max_pages))

