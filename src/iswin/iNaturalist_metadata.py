# this code is meant to download the metadata from iNaturalist

# must import aws tools package and dask (note dask needs pyarrow(?))
# then, download just the observations metadata (big CSV file)


import os
from dask import dataframe as dd
import pandas as pd
import requests
from bs4 import BeautifulSoup

latitude_range = [30,35]
longitude_range = [-100, -95]
Yr_list = ('2016','2017','2018','2019')

# make folder for iNaturalist data
os.mkdir("./iNat_data")

# example for taxa metadata (smaller)

## download metadata
#os.system('aws s3 cp s3://inaturalist-open-data/taxa.csv.gz ./iNat_data/taxa.csv.gz --no-sign-request')
## unzip
#os.system('gzip -d ./iNat_data/taxa.csv.gz')

## load in data with dask
#dask_taxa = dd.read_csv("./iNat_data/taxa.csv",sep="\t",dtype={"taxon_id": "float64", "ancestry": "str", "rank_level": "float64", "rank": "str", "name": "str", "active":"boolean"})
## subset metadata
#dask_taxa_false = dask_taxa[dask_taxa['active']==False]
#taxon_id = dask_taxa_false['taxon_id'] 
# taxon_id.compute() # dask --> numpy array 


# download observations metadata (big! will take a while)
os.system('aws s3 cp s3://inaturalist-open-data/observations.csv.gz ./iNat_data/observations.csv.gz --no-sign-request')
# extract observations metadata (will be 33 GB extracted! 0__0 )
os.system('gzip -d ./iNat_data/observations.csv.gz')

dask_obs = dd.read_csv("./iNat_data/observations.csv",sep="\t",dtype={"observation_uuid": "str", "observer_id": "float64", "latitude": "float64", "longitude": "float64", "positional_accuracy":"float64", "taxon_id":"float64", "quality_grade":"str", "observed_on":"str","anomaly_score":"float64"})

# then, subset the metadata according to input lat, lon, and time restrictions
dask_obs_subset = dask_obs[(dask_obs['latitude'].between(latitude_range[0],latitude_range[1],inclusive='neither'))
& (dask_obs['longitude'].between(longitude_range[0],longitude_range[1],inclusive='neither'))
& (dask_obs['quality_grade']=='research')
& (dask_obs['observed_on'].str.startswith(Yr_list))]

# compute list using dask... (takes ~3-5 min)
print('subsetting iNaturalist metadata...')
obs_subset = dask_obs_subset.compute()

# save the metadata list?

# the subsetted observation IDs will then be used to grab image IDs from iNaturalist website
# each observation has a webpage accessible by https://www.inaturalist.org/observations/<uuid>


res = requests.get('https://www.inaturalist.org/observations/' + obs_subset.iloc[1,0])
soup = BeautifulSoup(res.content,'html.parser')
photo_id = soup.find('div', class_='image-gallery-image')

for link in soup.find_all('a'):
    print(link.get('href'))

# seeeeems like beautiful soup is not working... maybe we go with selenium instead? also not working
# it seems like we cannot webscrape arghhhhhhhhhhhhhhhh b/c it verifies we are human.

# or we can just download another HUGE metadata file :////
# the photos metadata file will be 1.5 times the size of the observation metadata. (50 GB!!!)


##### THIS MAY ALL BE OBSOLETE B/C WE PROBABLY OUGHT TO USE THE INATURALIST API INSTEAD!
