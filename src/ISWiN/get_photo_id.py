import numpy as np
import pandas as pd
from pyinaturalist import *
client = iNatClient()

# these are placeholder names
latitude_range = [30,31]
longitude_range = [-100, -99]
Yr_list = [2011,2012]

response = get_observations(
       nelat= latitude_range[1],
    nelng= longitude_range[1],
    swlat= latitude_range[0],
    swlng= longitude_range[0],
    year=Yr_list,
    photo_license=['CC0','CC-BY-NC'],
    only_id = 1,
    per_page = 50) 

result_num = response["total_results"]
num_page = int(np.ceil(result_num / 50)) # get total number of pages

print('fetched observations. total number: ' + str(result_num))

# make an array that collects all the IDs.
id_list = pd.DataFrame(columns = ['obs_id','photo_id','extension'])

print('putting photo IDs into list...')

for i in range(num_page):
    response = get_observations(
       nelat= latitude_range[1],
    nelng= longitude_range[1],
    swlat= latitude_range[0],
    swlng= longitude_range[0],
    year=Yr_list,
    photo_license=['CC0','CC-BY-NC'],
    per_page = 50,
    page = i+1) 

    myobs = Observation.from_json_list(response)
    
    n_obs = int(result_num - 50*(i))
    if n_obs > 50: n_obs = 50

    for j in range(n_obs):
        id_list.loc[50*i + j] = [myobs[j].id, myobs[j].photos[0].id, myobs[j].photos[0].url.rsplit('.',1)[-1]]
        # assigns next row of id_list to obs_id, photo_id, and photo file extension

    print('page ' + str(i+1) + ' done.')

# this script now successfully gets a dataframe of photo IDs from a given location range and year list!

print(id_list) # perhaps we should save this dataframe in a folder or something?

# additionally, we should add rows for the lat, lon, and time of observation!!!