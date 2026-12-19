# Inferring Soil Water from iNaturalist (ISWiN)
A tool to acquire soil moisture from iNaturalist photos. 



## Overview 
Inferring Soil Water from iNaturalist (ISWiN) is a convolutional neural network (CNN) based model that predicts soil water content from iNaturalist photos and precipitation records. Soil moisture content is important for climate modeling as it influences temperature and humidity through turbulent heat fluxes. However, these datasets are not readily accessible and are quite sparse.  Therefore, we developed this machine learning (ML) model that extracts latent features from iNaturalist photos of plants and uses regional precipitation records to predict soil water content. 

![image](/design/model.png)
*Diagram of model inputs and design. iNaturalist photos were obtained directly from their website (iNaturalist. Available from https://www.inaturalist.org. Accessed 12/14/26). Precipitation plot obtained from Silber et al. Soil senor image obtained from https://arm.gov/capabilities/instruments/stamp.*


## Intended Audience
This package is designed specifically for the following audiences: 

1) Climate scientists or general researchers interested in using the soil water data
2) ML researchers interested in benchmarking, testing, our improving our model design.
3) Individuals interested in using their own plant photos to predict local soil moisture content. 

However, the framework of this model is very modular and will support other intedended users. If our package does not include a functionality you are interested in, please communicate directly with the collaborators. 

NOTE: This package is still in development. Once the package is finalized, we will have all functionalities necessarily to support each intendend audience. 

## Installing the Package
This package requires Python v. 3.12 or higher. 

Clone the repository from GitHub by running the following command in terminal
```bash
git clone git@github.com:soilDAT/ISWiN.git
```

This repository includes an `environment.yaml` file, which specifies all required packages and versions to be installed by either pip or conda. To create a conda environment according to these specifications, run the following commands from the project root (ISWiN/): 

```bash
conda env create -f environment.yaml
conda activate env-iswin
```

This environment can also be removed with the following command:
```bash
conda remove env-iswin --all
```

After the virtual environment is activated, from the top level of the resposity, run 
```bash
pip install --no-deps -e .
```
to install the package. The flag `--no-deps` installs the package without installing its dependencies and `-e` installs the package as an editable install. 

## Example Usage
The following code blocks walk through a simple example of predicting the soil moisture levels for 

- **Region**: Southern Great Plains (SGP)
    - latitude: [36, 37], 
    - longitude: [-98, -97] 
- **Date Range**: 2023, 2024

(*Note: latitudes south of the equator and longitudes west of the prime meridian are denoted with negative values*)

First, import all necessary packages
```python
import ISWiN
```
**CHECK : this is how it works**

### 1. Load all datasets and package the data for training
The `load_data` function is used to download and load all datasets (iNaturalist photos, precipitation records, and soil water content) for specified regions and dates. This function reshapes all data to the required input size and normalizes inputs for training. The datasets are split into train and test sets. The data is formatted for both the kernel regression (precipitation -> soil water) and the convolutional neural network model (iNaturalist -> soil water).  

```python
from ISWiN.data_loader import load_data

lat_range = [36, 37]        #latitude range
long_range = [-98, -97]     #longitude range
Yr_list = [2023, 2024]      #list of years
max_pages = 100             #max number of pages to download (50 images per page)
PHOTO_SHAPE = [224, 224]    #standardized shape for photos
test_months = [3, 7]        #witheld test months

### Load and process the data ###

kernel_data, cnn_data = load_data(latitude_range = lat_range, 
    longitude_range = long_range, Yr_list = Yr_list,
    max_pages = max_pages, shape = PHOTO_SHAPE, 
    test_months = test_months ) 
```

### 2. Training and Evaluating the Kernel Regression Model
The kernel regression model in `src/ISWiN/regression.py` maps monthly precipitation averages to soil water content. The model is trained and then evaluated on both the training and test datasets with the following code

```python
from ISWiN.regression import kernel_regression
from ISWiN.data_loader import load_data

# Specify the region and years
lat_range = [36,37]
long_range = [-98,-97]
Yr = [2023, 2024]
#Specify test months to be witheld from training
test_months = [3, 7, 21]

kernel_data, cnn_data = load_data(latitude_range = lat_range, longitude_range = long_range, 
                                    Yr_list = Yr, max_pages = 1, test_months = test_months)


kernel_regression(kernel_data = kernel_data, latitude_range = lat_range, 
                    longitude_range = long_range, Yr_list = Yr)
```
The results (.npy) and the figures (.png) are saved to the folder `results/`.

### 3. Training and Evaluating the Convolutional Neural Network (CNN) 
The convolutional  model in `src/ISWiN/model.py` maps iNaturalist photos grouped by month to soil water content. The model is trained and then evaluated on both the training and test datasets with the following code

```python
from ISWiN.model import train_cnn, predict_cnn
from ISWiN.data_loader import load_data

# Specify the region and years
lat_range = [36,37]
long_range = [-98,-97]
Yr = [2024]

#Specify test months to be witheld from training
test_months = [3, 7]

kernel_data, cnn_data = load_data(latitude_range=lat_range, longitude_range=long_range, 
Yr_list=Yr, max_pages = 50, test_months=[3,7])

model, loss_array = train_cnn(cnn_data, num_epochs=2000)

predict_cnn(model, cnn_data, latitude_range=lat_range, longitude_range=long_range, 
Yr_list=Yr,)
```
The results (.npy) and the figures (.png) are saved to the folder `results/`.


### (Optional) Download the iNaturalist Dataset
This section is intended for users only interested in downloading the iNaturalist photos. 

The photos for the specified region and dates are downloaded to a directory `~/iNat_photos_YYYYMMDDHHMMSS` where `YYYYMMDDHHMMSS` specifies the date and time of download. 

```python
lat_range = [30.5, 31]      #latitude range
long_range = [-100, -99.5]  #longitude range
Yr_list = [2018]            #list of years
max_pages = 100             #max number of pages to download (50 images per page)

### get the photo ID for all images of plantae in the specified region and time ###
id_list = get_photo_id(latitude_range = lat_range, 
    longitude_range = long_range, Yr_list = Yr_list, 
    max_pages = max_pages) 

### save the images to a time-stamped directory ###
photo_dir = get_photos(id_list) 

```
## Current and Future Scope
This package currently covers the following functionality:
- subsetting, downloading, and formatting all relevant data
- training and testing precipitation regression model at SGP site
- training and testing photo CNN model at SGP site

Future intended functionality that is not currently included:
- combining precipitation and photo data into one model
- expanding spatial coverage of training data with USCRN soil moisture observations
- using pre-trained model to predict/visualize soil moisture at other sites
- incorporating user-provided photo directories

The full list of candidate components is labelled in GitHub Issues, with an additional label indicating what components have been finished. The rest are left for future work.

## Contributors
This repository contains the final project for the Unversity of Washington course *Software Development For Data Scientists (CSE583)*. The contributors are listed below:

- Adity Rani (Department of Information Management): 
    - Design: five user stories; group discussion on use cases and constitution
    - Code: edited and wrote many docstrings to Numpy style guidelines, addressed many ruff style errors 
    - Tests: four tests in `test_get_photo_id.py`
    - Other: dependencies in `environment.yaml` and `pyproject.toml`, 
- Amy Rude (Department of Applied Mathematics): 
    - Design: eight user stories; group discussion on use cases and constitution 
    - Code: `data_loader.py`, `regression.py`, and `model.py`
    - Tests: `test_data_loader.py`
    - Other: wrote majority of `README.md`
- Caleb Fried (Department of Atmospheric and Climate Science): 
    - Design: ten user stories; group discussion on use cases and constitution; wrote majority of GitHub issues on Use Case 1 (and its System Responsabilities), and Candidate Components for Use Cases 1 and 2.
    - Code: `download_photos.py`, `get_photo_id.py`, and first draft of `download_precip.py`
    - Tests: four tests in `test_get_photo_id.py`
    - Other: found all datasets
- Lila Perkins (Department of Applied Mathematics):
    - Design: seven user stories; group discussion on use cases and constitution; wrote majority of GitHub issues on Use Case 2 and 3 (and their System Responsibilities) and for Candidate Components for Use Case 3.
    - Code: `download_arm_data.py` and second draft of `download_precip.py`
    - Tests: `test_download_precip.py` and `test_download_photos.py`
    - Other: implemented the continuous integration

## Generative AI Statement
Our group collectively decided not to use generative AI for any structural part of this assignment. The Google search AI overview was used for some syntax help when coding up the data loading functions and for understanding errors. Specific instances are listed below:
    - Google AI overview was used to help implement `parallel` to download the iNaturalist photos from AWS. 
    - AI was used to learn about kernel ridge regression, CNN, RNN, and using API with the iNaturalist website by team members who were not the leading these components.
    - Google AI overview was used for understanding errors when implementing `tmp_path` in the test files. 



## Citations
iNaturalist Licensed Observation Images was accessed on 12/18/2026 from https://registry.opendata.aws/inaturalist-open-data.

Atmospheric Radiation Measurement (ARM) user facility. 2016. Soil Temperature and Moisture Profiles (STAMP), 2016-02-22 to 2026-12-13, Southern Great Plains (SGP) Lamont, OK (Extended and Co-located with C1) (E13). Compiled by J. Kyrouac, D. Cook, B. Ermold, S. Pal, R. Sullivan and E. Keeler. ARM Data Center. Data set accessed 2026-12-16 at http://dx.doi.org/10.5439/1238260.

Copernicus Climate Change Service (2022): ERA5-Land monthly averaged data from 1950 to present. Copernicus Climate Change Service (C3S) Climate Data Store (CDS). DOI: 10.24381/cds.68d2bb30 (Accessed on 16-12-2026)

Silber, Israel, et al. "Synthesis of ARM User Facility Surface Rainfall Datasets to Construct a Best Estimate Value Added Product (PrecipBE)." Atmospheric Measurement Techniques 19.2 (2026): 485-506.

O. Tange (2018): GNU Parallel 2018, March 2018, ISBN 9781387509881, DOI: https://doi.org/10.5281/zenodo.1146014

## Status

- [X] `__init__.py` 
- [X] `data_loader.py`
  - [X] change from ISWiN... import * to from ISWiN... import function (for style reasons)
  - [X] remove the todo comment at the top (?)
  - [X] finish `data_load` docstring
  - [X] put the last four lines into a `if __main__` statment
  - [X] put data into format for `model.py`
- [X] `download_photos.py` 
  - [X] save data into a `./data/` directory instead of to the user's home directory (if possible)
  - [ ] (optional) add a cleanup function to delete photos after they are used
  - [X] remove (?) `f1.closed` (this is a ruff linter issue but not entirely sure how we go about fixing it) <- made it into a raise error statement (should make a test for it now though)
- [X] `download_precip.py` 
  - [X] add docstring
  - [X] add inputs to the `get_precip` function
  - [ ] (optional) fix API key 
  - [X] add a `data_dir` input (this is if we add a way to not save the photos in the user home directory)
- [X] `get_photo_id.py`
  - [X] change from ISWiN... import * to from ISWiN... import function (for style reasons)
  - [X] remove TODO add input tests to the `get_photo_id` function
  - [X] delete `client = iNatClient()` (this is a ruff linter issue)
- [X] `model.py`
  - [X] write rnn for precip 
    - [X] add docstring
  - [X] write write cnn for photos
    - [X] add docstring
  - [ ] (bonus) combine precip and photos
- [ ] NEW components (in importance order)
  - [X] `download_arm_data.py`
  - [ ] (extension for use case 3) `eval_model.py` for evaluating model performance
- [X] TEST
  - [X] send downloaded photos for test to a `tmp_path` directory with pytest instead of the users home dir
  - [X] add `test_get_photo_id_checks.py` into `test_get_photo_id.py` (one test file per code file) (DO NOT DO THIS UNTIL THEY GRADE HW3)
  - [X] `test_data_loader.py`
    - [X] change from ISWiN... import * to from ISWiN... import function (for style reasons)
  - [X] need to add tests to `test_download_precip.py`
  - [ ] (extension for full test coverage) test files for `model.py`, `regression.py`, `download_arm_data.py`
- [X] administrative files
  - [X] `pyproject.toml`
      - [X] update dependencies (should be same as pkgs in `environment.yaml`)
  - [X] `environment.yaml`
    - [X] add `pillow` (used in `data_loader`)
  - [X] `testsuite.yaml`
      - [X] ruff linter with docstring option 
  - [X] `.gitignore`
      - [X] add `test/data` <- don't need this anymore because we can user `tmp_path` from pytest
  - [X] when we are "finished", we need to try and load/run the package in a new blank environment
- [X] DESIGN
  - [X] need to finish/check `consitution.md`
  - [X] finish candidate components in issues
    - [X] issue #31 (export soil moisture) 
      - whole thing
    - [X] issue #30 (save/load model)
      - whole thing
    - [X] issue #29 (predict soil moisture)
      - just tests 
    - [X] issue #28 (data loader)
      - whole thing
    - [X] issue #14 (download iNaturalist photos)
      - whole thing
    - [X] issue #13 (download iNaturalist metadata)
      - whole thing
    - [X] issue #12 (download precip data)
      - whole thing
    - [X] issue #32 (evaluate ML model)
      - just tests
    - [X] issue #15 (train ML model)
      - just test
    - [X] issue #11 (download soil moisture training data)
      - just tests
    - [X] issue #34 (process user photos) 
      - whole thing
    - [X] issue #33 (visualize soil moisture)
      - whole thing
  - [X] indicate which candidate components are for later versions
  - [X] final presentation 
