
"""Tests for download_photos.py."""
import os

import pandas as pd
import pytest

from ISWiN.download_photos import get_photos
from ISWiN.get_photo_id import get_photo_id

# using texas 1971 as mini test case (same as for test_get_photo_id.py)
texas1971_test_df = pd.DataFrame({'obs_id': [198292769],
                                 'photo_id': [349461270],
                                 'extension': ['jpg']})

sea2026_test_df = pd.DataFrame({'obs_id': [419574298],
                                 'photo_id': [773268906],
                                 'extension': ['jpg']})

def test_smoke(tmp_path):
    """Smoke Test.

    author: lilaperkins
    reviewer: amysrude
    category: smoke test.
    calls get_photos on a single known photo 
    passes if function runs without errors
    """
    get_photos(texas1971_test_df, data_dir=str(tmp_path))

def test_one_shot(tmp_path):
    """One Shot Test.

    author: lilaperkins
    reviewer: amysrude
    category: one shot test.
    calls get_photos on a single known photo (Texas 1971)
    passes if the output matches the expected output
        1. a photo titled '349461270.jpg' in the home/.../iNAT_photos_[time] folder 
        2. the photo list content includes 's3://inaturalist-open-data/photos/349461270/small.jpg', 
            '/iNat_photos_' and '/349461270.jpg --no-sign-request'
            (i.e. the three parts of the photo list text that don't change based on user or time) 
    """
    texas1971_folder_path = get_photos(texas1971_test_df, data_dir=str(tmp_path))

    texas1971_photo_path = os.path.join(texas1971_folder_path, '349461270.jpg')
    texas1971_photo_list_path = os.path.join(texas1971_folder_path, 'photo_list.txt')

    # check that the files exist
    assert os.path.isfile(texas1971_photo_path)
    assert os.path.isfile(texas1971_photo_list_path)

    # check that the photo list includes what we expect
    with open(texas1971_photo_list_path) as photo_list:
        photo_list_text = photo_list.read()
        assert('s3://inaturalist-open-data/photos/349461270/small.jpg' in photo_list_text)
        assert( str(tmp_path) in photo_list_text)
        assert('/349461270.jpg --no-sign-request' in photo_list_text)



def test_edge_test(tmp_path):
    """Edge test.

    author: lilaperkins
    reviewer: amysrude
    category: edge test.
    calls get_photos with an empty data frame
    passes if it raises a LookupError with the correct message
    """
    empty_df = pd.DataFrame()

    with pytest.raises(LookupError, match = 'The input id_list is empty. get_photos requires that the id_list is not empty.'):
        get_photos(empty_df, data_dir=str(tmp_path))



def test_pattern(tmp_path):
    """Pattern Test.

    author: lilaperkins
    reviewer: amysrude
    category: pattern test. 
    As we increase the length of id_list input to get_photos, 
    the number of photos in the 'home/.../iNAT_photos_[time]' folder is non-decreasing.
    """
    latlist = [30.5,31]
    lonlist = [-100, -99.5]
    Yr_list = [2010, 2011, 2012]
    
    num_photos_list = []
    for i in range(len(Yr_list)):
        id_list = get_photo_id(latlist,lonlist,Yr_list[:i + 1])
        
        photo_paths = get_photos(id_list, data_dir=str(tmp_path))

        count = 0
        for path in os.listdir(photo_paths):
            if os.path.isfile(os.path.join(photo_paths, path)):
                count += 1

        num_photos_list.append(count)
    
    assert all(num_photos_list[i] <= num_photos_list[i + 1] for i in range(len(num_photos_list) - 1))

