import os
import pandas as pd
from ISWiN.download_photos import get_photos
from ISWiN.get_photo_id import get_photo_id

# using Iowa 1971 as mini test case (same as for test_get_photo_id.py)
iowa1971_test_df = pd.DataFrame({'obs_id': [30576050],
                                 'photo_id': [47774852],
                                 'extension': ['jpg']})

sea2026_test_df = pd.DataFrame({'obs_id': [419574298],
                                 'photo_id': [773268906],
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
        1. a photo titled '47774852.jpg' in the home/.../iNAT_photos_[time] folder 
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

    calls get_photos with an empty data frame
    passes if it makes a 'home/.../iNAT_photos_[time]' folder
    that only contains an empty photo_list.txt file and nothing else
    """

    empty_df = pd.DataFrame()

    empty_path = get_photos(empty_df)
    empty_photo_list_path = os.path.join(empty_path, 'photo_list.txt')

    assert os.path.isfile(empty_photo_list_path) # exists
    assert(os.stat(empty_photo_list_path).st_size == 0) # is empty



def test_pattern():
    """
    author: lilaperkins
    reviewer: amysrude
    category: pattern test 


    As we increase the length of id_list input to get_photos, 
    the number of photos in the 'home/.../iNAT_photos_[time]' folder is non-decreasing.
    """

    latlist = [30.5,31]
    lonlist = [-100, -99.5]
    Yr_list = [2010, 2011, 2012]
    
    num_photos_list = []
    for i in range(len(Yr_list)):
        id_list = get_photo_id(latlist,lonlist,Yr_list[:i + 1])
        
        photo_paths = get_photos(id_list)

        count = 0
        for path in os.listdir(photo_paths):
            if os.path.isfile(os.path.join(photo_paths, path)):
                count += 1

        num_photos_list.append(count)
    
    assert all(num_photos_list[i] <= num_photos_list[i + 1] for i in range(len(num_photos_list) - 1))

