# starting from list of photo_ids gotten from get_photo_id.py, download photos from aws
import pandas as pd
import os


# format of aws s3://inaturalist-open-data/photos/[photo_id]/medium.[extension]

os.mkdir("~/iNat_photos")

for i in range(len(id_list)):
    photo_str_1 = str(id_list.at[i,'photo_id']) + '/small.' + str(id_list.at[i,'extension'])
    photo_str_2 = str(id_list.at[i,'photo_id']) + '.' + str(id_list.at[i,'extension'])
    aws_str = 'aws s3 cp s3://inaturalist-open-data/photos/'
    os.system(aws_str + photo_str_1 +' ~/iNat_photos/' + photo_str_2 + ' --no-sign-request')

# this is slow!!! and we need to grab hundreds of photos. We can do it like this instead
# aws s3 cp --recursive s3://<bucket>/<folder> <local_folder> 