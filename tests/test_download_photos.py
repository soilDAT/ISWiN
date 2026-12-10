import os

import pandas as pd

from ISWiN.download_photos import get_photos

# using Iowa 1971 as mini test case (same as for test_get_photo_id.py)
iowa1971_test_df = pd.DataFrame({'obs_id': [30576050],
                                 'photo_id': [47774852],
                                 'extension': ['jpg']})

def test_smoke():
    """
    author: lilaperkins
    reviewer: amysrude
    category: smoke test

    calls get_photos on a single known photo 
    passes if function runs without errors
    """
    
    get_photos(iowa1971_test_df)

def test_one_shot():
    """
    author: lilaperkins
    reviewer: amysrude
    category: one shot test

    calls get_photos on a single known photo (Iowa 1971)
    passes if the output matches the expected output
        1. a photo titled '47774852.jpg' in the home/iNAT_photos_[time] folder 
        2. the photo list content includes 's3://inaturalist-open-data/photos/47774852/small.jpg', 
            '/iNat_photos_' and '/47774852.jpg --no-sign-request'
            (i.e. the three parts of the photo list text that don't change based on user or time) 
    """
    
    iowa1971_folder_path = get_photos(iowa1971_test_df)

    iowa1971_photo_path = os.path.join(iowa1971_folder_path, '47774852.jpg')
    iowa1971_photo_list_path = os.path.join(iowa1971_folder_path, 'photo_list.txt')

    # check that the files exist
    assert os.path.isfile(iowa1971_photo_path)
    assert os.path.isfile(iowa1971_photo_list_path)

    # check that the photo list includes what we expect
    with open(iowa1971_photo_list_path) as photo_list:
        photo_list_text = photo_list.read()
        assert('s3://inaturalist-open-data/photos/47774852/small.jpg' in photo_list_text)
        assert('/iNat_photos_' in photo_list_text)
        assert('/47774852.jpg --no-sign-request' in photo_list_text)



def test_edge_test():
    """
    author: lilaperkins
    reviewer: amysrude
    category: edge test 
    """

def test_pattern():
    """
    author: lilaperkins
    reviewer: amysrude
    category: pattern test 
    """
