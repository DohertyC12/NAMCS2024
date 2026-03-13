# NAMCSHC 2024 Data Analysis Project

Analysis of the namcshc2024_R.rds dataset using Python, Jupyter Notebooks, and data science tools.

## Project Structure

- **data/** - Raw and processed data files
- **notebooks/** - Jupyter notebooks for analysis
- **requirements.txt** - Python package dependencies

## Setup Instructions

### 1. Create Conda Environment
```bash
conda env create -f environment.yml
conda activate namcshc2024-analysis
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Copy Data File
Place the `namcshc2024_R.rds` file in the `data/` directory.

### 4. Start Jupyter Notebook
```bash
jupyter notebook
```

## Dependencies

- **pyreadr** - Read R data files (.rds)
- **pandas** - Data manipulation and analysis
- **numpy** - Numerical computing
- **jupyter/jupyterlab** - Interactive notebooks
- **matplotlib & seaborn** - Data visualization
- **scikit-learn** - Machine learning utilities

## Usage

1. Open `notebooks/01_load_and_explore.ipynb` to start
2. Load the data using `pyreadr.read_r()`
3. Explore, clean, and analyze the data
