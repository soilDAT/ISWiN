"""
Download photos from the aws hosted iNaturalist open dataset to 
a unique directory on the user's local machine given a list of photo_ids.

Module contains the get_photos function which downloads photos from aws 
hosted iNaturalist to a unique directory on user's computer.
"""


import datetime
import os


def get_photos(id_list, data_dir=None):
    """Download photos from the aws hosted iNaturalist open dataset to
    a unique directory on the user's local machine given a list of photo_ids.

    Parameters
    ----------
    id_list : DataFrame
        Data array from get_photo_id.py containing the following metadata (columns):
        - obs_id : observation ID
        - photo_id : photo ID
        - extension : photo file extension (e.g. .jpg)
    data_dir : string, optional
        the path to the directory the user wants to store their data at
        if no data_dir is inputed then defaults to saving in the ./data/photos folder

    Returns
    -------
    dir_str : string
        String containing the folder path
    """
    num_photos = len(id_list)
                         
    if num_photos == 0:
        raise LookupError('The input id_list is empty. get_photos requires that the id_list is not empty.')
    

    dt_str = datetime.datetime.now().strftime('%Y%m%d%H%M%S%f') # current time

    if data_dir is None:
        data_dir = "./data" 

    dir_str = os.path.join(data_dir, "photos", dt_str) # unique directory to save photos in (labelled with time)

    
    if not os.path.isdir(dir_str):
        os.makedirs(dir_str) # make directory for photos if one for this time does not already exist

    print(str(num_photos) + ' photos to download. setting up directory at ' + dir_str + '...')

    # format of aws photo paths is: s3://inaturalist-open-data/photos/[photo_id]/medium.[extension]

    # from the dataframe, get a textfile with exact commands to grab each photo
    os.system("touch " + dir_str + "/photo_list.txt") # make a txt file of commands
    with open(dir_str + "/photo_list.txt","a") as f1:
        for i in range(len(id_list)):
            photo_str_1 = str(id_list.at[i,'photo_id']) + '/small.' + str(id_list.at[i,'extension'])
            photo_str_2 = str(id_list.at[i,'photo_id']) + '.' + str(id_list.at[i,'extension'])
            aws_str = 's3://inaturalist-open-data/photos/'
            f1.write(aws_str + photo_str_1 + ' ' + dir_str + '/' + photo_str_2 + ' --no-sign-request') #write commands to file
            if i < (len(id_list)-1):
                f1.write('\n') # new line except final entry
    # f1.closed
    if not f1.closed:
        raise AssertionError('the photo_list.txt file in download_photos.py did not get closed') # make sure file is closed

    # this code then downloads every photo in photo_list.txt from AWS
    # downloading done in parallel for speed; columns separate the three inputs to aws s3 cp (file path, target path, creds)
    os.system("cat " + dir_str + "/photo_list.txt" + " | parallel --colsep ' ' aws s3 cp {1} {2} {3}")

    print('...download complete.')

    # save id_list in same directory
    id_list_dir_str = dir_str + "/photos_info.csv"
    id_list.to_csv(id_list_dir_str, index=False)

    return dir_str
