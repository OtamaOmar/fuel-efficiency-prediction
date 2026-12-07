# Fuel Efficiency Prediction

This project predicts a car's fuel efficiency in miles per gallon (MPG) from its specifications, using official US EPA fuel-economy test data for model years 2020 to 2026. Five regression models (Random Forest, Decision Tree, Neural Network, K-Nearest Neighbors and Linear Regression) are trained on the same data and compared with MAE, RMSE and R². The goal is to see which kind of model best captures how engine size, power, weight and drivetrain determine fuel economy.

## Dataset

- **Name:** Data on Cars used for Testing Fuel Economy, US Environmental Protection Agency (EPA)
- **Source:** https://www.epa.gov/compliance-and-fuel-economy-data/data-cars-used-testing-fuel-economy
- **Files used:** six annual Excel files (model years 2020, 2022, 2023, 2024, 2025, 2026)
- **Size:** 25,929 rows after merging. 22,670 remain after dropping rows with missing values, and 20,827 after outlier removal. The last figure is the data the models were trained and tested on.
- **Target:** `RND_ADJ_FE`, the rounded adjusted fuel economy, in MPG.
- **Features (10):** car make, model year, rated horsepower, number of cylinders, number of gears, equivalent test weight (lbs), fuel type, engine displacement (L), test procedure (driving cycle) and fuel-economy unit.

The data is not stored in this repository. See [data/README.md](data/README.md) for download steps and the expected file names.

## Approach

**Preprocessing** (see `code/fuel_efficiency_models.ipynb`)

1. Read the six Excel files, keep the needed columns and rename them.
2. Drop rows with any missing value (25,929 to 22,670 rows).
3. Remove outliers with the 1.5 x IQR rule on fuel efficiency, horsepower, test weight and engine size (22,670 to 20,827 rows). Fuel efficiency was also required to be at least 0.1 MPG.
4. Split 80/20 into 16,661 training and 4,166 test rows. All models use `random_state=42`, except Linear Regression, which uses 0.

**Encoding.** Random Forest and Decision Tree use label-encoded categorical columns. Neural Network, KNN and Linear Regression use one-hot encoding (77 input features) and standardized inputs.

**Models**

| Model | Configuration |
|---|---|
| Random Forest | 100 trees, other settings at scikit-learn defaults |
| Decision Tree | scikit-learn defaults |
| Neural Network | Keras, dense layers 64-32-1 with ReLU, Adam (learning rate 0.0005), MSE loss, early stopping on validation loss (patience 10), inputs and target standardized. Training stopped at epoch 58. |
| K-Nearest Neighbors | k = 10 |
| Linear Regression | ordinary least squares |

## Results

Test-set results from the notebook (4,166 held-out rows):

| Model | MAE (MPG) | RMSE (MPG) | R² |
|---|---|---|---|
| **Random Forest** | **1.1733** | **1.9048** | **0.9693** |
| Decision Tree | 1.2062 | 2.0807 | 0.9634 |
| Neural Network | 1.8106 | 2.6341 | 0.9414 |
| K-Nearest Neighbors | 2.0608 | 3.1640 | 0.9154 |
| Linear Regression | 3.3487 | 4.5741 | 0.8209 |

**Winner: Random Forest.** It has the lowest error and highest R² of the five models. Tree-based models did best, which suggests the relationship between vehicle specifications and MPG is non-linear. Linear Regression is the weakest, with an R² of 0.8209 on the test set (0.8249 on the training set).

**Limitations**

- Each result comes from a single train/test split, with no cross-validation and no hyperparameter tuning.
- The data contains several test records per vehicle, so similar rows can fall in both the training and test sets. The scores may therefore be optimistic for unseen vehicles.
- The neural network is not seeded, so re-running it will give slightly different numbers.

## How to run

Developed with Python 3.12.

```bash
# 1. Install
pip install -r requirements.txt

# 2. Get the data: follow data/README.md and place the six Excel files in data/

# 3. Run the analysis (run from the code/ folder)
cd code
jupyter notebook fuel_efficiency_models.ipynb
```

Optional, also from the `code/` folder:

```bash
streamlit run app.py          # interactive prediction app
python make_visuals.py        # regenerates the model charts in docs/
python make_report.py         # regenerates docs/FuelML_Report.pdf
python make_pptx.py           # regenerates docs/FuelML_Presentation.pptx
python merge_excel.py --help  # standalone Excel merge utility
```

## Repository structure

```
code/   notebook with the full pipeline, Streamlit app, and helper scripts
data/   download instructions (data files are not committed)
docs/   project report (PDF), presentation (PPTX), and model charts
```

## Project context

Team project for the CSCI 417 Machine Intelligence course at Nile University.

Team: Omar Tarek, Hamza Salah, Islam Hamdy.
