# Inferring Soil Water from iNaturalist (ISWiN)
A tool to acquire soil moisture from iNaturalist photos. 

Contributors List
- Adity Rani
- Amy Rude
- Caleb Fried
- Lila Perkins



**TODO - things we need to add to the README:**

1. Who the intended audience is
2. How to install the package 
   - conda env, `pip install -e .`, ... 
3. A simple example of how to use the library (this might require specifying how to aquire any dataset(s) needed to run the example)
4. A list of all the team members who contributed and what their contributions were
5. How generative AI was used in developing the project

**TODO - things we need to do for the rest of the project:**

- [ ] `__init__.py` 
  - [ ] i don't really know what we are supposed to do here...
- [ ] `data_loader.py`
  - [X] change from ISWiN... import * to from ISWiN... import function (for style reasons)
  - [ ] remove the todo comment at the top (?)
  - [X] finish `data_load` docstring
  - [X] put the last four lines into a `if __main__` statment
  - [ ] check what we need outputed for `model.py`
    - [ ] add a `build_dataset` function that formats the data (photos, precip, labels from ARM, etc.) into an east form for `model.py`
- [ ] `download_photos.py` 
  - [X] save data into a `./data/` directory instead of to the user's home directory (if possible)
  - [ ] add a cleanup function to delete photos after they are used
  - [X] remove (?) `f1.closed` (this is a ruff linter issue but not entirely sure how we go about fixing it) <- made it into a raise error statement (should make a test for it now though)
- [ ] `download_precip.py` 
  - [ ] add docstring
  - [ ] add inputs to the `get_precip` function
  - [ ] fix API key 
  - [X] add a `data_dir` input (this is if we add a way to not save the photos in the user home directory)
- [ ] `get_photo_id.py`
  - [ ] change from ISWiN... import * to from ISWiN... import function (for style reasons)
  - [ ] remove TODO add input tests to the `get_photo_id` function
  - [X] delete `client = iNatClient()` (this is a ruff linter issue)
  - [ ] save lat and lon in addition to `place_guess` (i think we need to do this for ARM)
- [ ] `model.py`
  - [ ] write baseline model on precip data only
    - [ ] add docstring
  - [ ] write full model with photos
    - [ ] add docstring
- [ ] NEW components (in importance order)
  - [ ] `download_arm.py`
  - [ ] `eval_model.py`
- [ ] TEST
  - [X] send downloaded photos for test to a `tmp_path` directory with pytest instead of the users home dir
  - [ ] add `test_get_photo_id_checks.py` into `test_get_photo_id.py` (one test file per code file) (DO NOT DO THIS UNTIL THEY GRADE HW3)
  - [ ] `test_data_loader.py`
    - [ ] change from ISWiN... import * to from ISWiN... import function (for style reasons)
  - [ ] need to add tests to `test_download_precip.py`
  - [ ] need to add tests to `test_model.py`
  - [ ] test files for new component files
- [ ] administrative (?) files
  - [ ] `pyproject.toml`
  - [ ] `environment.yaml`
    - [ ] add `pillow` (used in `data_loader`)
  - [ ] `testsuite.yaml`
  - [ ] `.gitignore`
      - [X] add `test/data` <- don't need this anymore because we can user `tmp_path` from pytest
  - [ ] when we are "finished", we need to try and load/run the package in a new blank environment
- [ ] DESIGN
  - [ ] need to finish/check `consitution.md`
  - [ ] finish candidate components in issues
    - [ ] issue #31 (export soil moisture) 
      - whole thing
    - [ ] issue #30 (save/load model)
      - whole thing
    - [ ] issue #29 (predict soil moisture)
      - just tests 
    - [ ] issue #28 (data loader)
      - whole thing
    - [ ] issue #14 (download iNaturalist photos)
      - whole thing
    - [ ] issue #13 (download iNaturalist metadata)
      - whole thing
    - [ ] issue #12 (download precip data)
      - whole thing
    - [ ] issue #32 (evaluate ML model)
      - just tests
    - [ ] issue #15 (train ML model)
      - just test
    - [ ] issue #11 (download ARM training data)
      - just tests
    - [ ] issue #34 (process user photos) 
      - whole thing
    - [ ] issue #33 (visualize soil moisture)
      - whole thing
  - [ ] indicate which candidate components are for later versions
  - [ ] final presentation 
