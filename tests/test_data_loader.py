
"""Tests for data_loader.py."""
import numpy as np
import pytest

from ISWiN.data_loader import load_data


def test_data_loader_smoke(tmp_path):
    """Smoke test.

    author: amysrude
    reviewer: lilaperkins
    category: smoke test.
    """
    latlist = [30.5, 31]
    lonlist = [-100, -99.5]
    Yr_list = [2018]
    load_data(latitude_range=latlist, longitude_range=lonlist, Yr_list=Yr_list, max_pages = 1, data_dir=str(tmp_path))


def test_data_loader_edge_case(tmp_path):
    """Edge case.

    author: amysrude
    reviewer: lilaperkins
    category: edge case.
    description: this edge case tests the reshape_photo function. 
    If the shape dimensions are negative, it should raise an error.
    """
    lat_range = [29,29.5]
    long_range = [-100,-99]
    Yr = [2024]
    shape = [-224, 224]
    with pytest.raises(ValueError, match = 'The dimensions of the photograph must be positive.'): # error message happens in reshape_photo
        load_data(lat_range,long_range,Yr, shape = shape, data_dir=str(tmp_path))


def test_data_loader_one_shot(tmp_path):
    """One shot.

    author: amysrude
    reviewer: lilaperkins
    category: one shot test.
    description: The correct_time array was manually computed for the specified ranges. 
        This test compares the output of the sort_time() function to make sure that it correctly sorts the dates in chronological order. 
    """
    lat_range = [36,37]
    long_range = [-98,-97]
    Yr = [2024]
    correct_num = 50
    _, cnn_data = load_data(lat_range, long_range, Yr, max_pages=1, data_dir=str(tmp_path))
    count = cnn_data['n_train'] + cnn_data['n_test']
    np.testing.assert_allclose(count, correct_num)
    
    
def test_data_loader_pattern(tmp_path):
    """Pattern test.

    author: amysrude
    reviewer: lilaperkins
    category: pattern test.
    description: as the longitude range grows, the len of images should grow until it saturates at 50*max_pages.
    """
    lat_range = [29,30]
    Yr = [2024]
    max_pages = 1
    len_image = []
    for max_long in [-99, -98]:
        print()
        long_range = [-100, max_long]
        _, cnn_data = load_data(lat_range, long_range, Yr, max_pages = max_pages, test_months=[5], data_dir=str(tmp_path)) 
        num_image = int(cnn_data['n_train']+cnn_data['n_test'])
        len_image.append(num_image)
    assert all(len_image[i] <= len_image[i + 1] for i in range(len(len_image) - 1)) 
    assert all(len_image[i] <= int(50*max_pages) for i in range(len(len_image) - 1))

