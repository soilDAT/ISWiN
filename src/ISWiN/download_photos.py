"""Starting from the list of photo_ids gotten from get_photo_id.py, download photos from the
 aws hosted iNaturalist open dataset. """


import datetime
import os


def get_photos(id_list):
    """ Starting from the list of photo_ids gotten from get_photo_id.py, download photos from the
 aws hosted iNaturalist open dataset to a unique directory on the user's local machine. 

 Parameters
 ----------
 id_list : pandas DataFrame
         Data array from get_photo_id.py containing the following metadata (columns):
            - obs_id : observation ID
            - photo_id : photo ID
            - extension : photo file extension (e.g. .jpg)

Returns
-------
dir_str : string containing the folder path
    """

    num_photos = len(id_list)
                         
    if num_photos == 0:
        raise LookupError('The input id_list is empty. get_photos requires that the id_list is not empty.')
    

    dt_str = datetime.datetime.now().strftime('%Y%m%d%H%M%S') # current time
    dir_str = os.getenv('HOME') + "/iNat_photos_" + dt_str # unique directory to save photos in (labelled with time)

    os.mkdir(dir_str) # make directory for photos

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
    f1.closed # make sure file is closed

    # this code then downloads every photo in photo_list.txt from AWS
    # downloading done in parallel for speed; columns separate the three inputs to aws s3 cp (file path, target path, creds)
    os.system("cat " + dir_str + "/photo_list.txt" + " | parallel --colsep ' ' aws s3 cp {1} {2} {3}")

    print('...download complete.')
    return dir_str
