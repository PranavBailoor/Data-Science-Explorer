# Data Science Explorer

## Demo Video
https://drive.google.com/file/d/1qVrB8R5GI9RsEeUBQXrdaHnVmuqoc2r4/view?usp=sharing

## Project Description

Data Science Explorer is an interactive data analysis application built with Python and Gradio. It allows users to upload their own CSV datasets and explore, visualize, analyze, and clean their data through a simple graphical user interface.

The application combines concepts from computer science and data science, using libraries such as Pandas, NumPy, and Plotly to perform data analysis and generate interactive visualizations.

## Features

### 1. Dataset Overview
- Upload CSV files of your choosing.
- View a preview of the dataset.
- Display the number of rows and columns.
- Identify column data types and unique values.
- Detect missing values and duplicate rows.
- Generate descriptive statistics, including mean, median, minimum, and maximum.

### 2. Interactive Visualizations
Create and customize several types of graphs:
- Histograms
- Scatter plots
- Box plots
- Bar charts
- Line charts
- Pie charts
- Correlation heatmaps

Users can select columns, customize graph settings, and explore relationships and patterns within their data.

### 3. Statistics and Relationships
- Calculate descriptive statistics for individual columns.
- Compare two different columns.
- Calculate Pearson correlation for numerical variables.
- Visualize relationships between variables.

### 4. Data Cleaning and Export
- Identify missing values.
- Remove rows containing missing values.
- Replace missing numerical values with the mean.
- Replace missing categorical values with the mode.
- Fill missing values with zero or "Unknown".
- Remove duplicate rows.
- Export cleaned datasets as CSV files.

## Installation Instructions

### Step 1: Download the Project

Download or clone the project repository to your computer.

```bash
git clone https://github.com/PranavBailoor/Data-Science-Explorer
```

Alternatively, download the project files directly.

### Step 2: Navigate to the Project Folder

```bash
cd data-science-explorer
```

### Step 3: Install Dependencies

Install the required Python libraries using the requirements file.

```bash
pip install -r requirements.txt
```

This installs Gradio, Pandas, NumPy, Plotly, and Statsmodels.

## Running the Application

### Step 1: Start the Application

Run the following command in your terminal:

```bash
python app.py
```

Gradio will launch the application and provide a local web address.

### Step 3: Upload a Dataset

1. Select a CSV file from your computer.
2. Click **Load Dataset**.
3. Explore the dataset overview.
4. Navigate through the different application tabs.
5. Generate graphs, calculate statistics, and clean your data.
6. Download your cleaned CSV file if desired.

## Lessons Learned

I learned how to incorporate:
- CSV file handling
- Data manipulation and statistical analysis
- Interactive graphical user interfaces
- Data visualization and interpretation

By combining these concepts into one application, Data Science Explorer provides users with an easy way to understand and investigate real-world datasets.

## Opportunities

Potential Future Improvements:
- More visualization options
- Advanced statistical analysis
- Improved data cleaning
- Multi-Dataset comparison
- Support for more file formats

## Wins

I am proud that I was able to merge the knowledge and skills from two of the courses that I am taking and create something that highlights the both of them. I have been interested in data analysis for a while now and this project is a great way to start this journey.

## Notes

- The application uses only CSV files.
- The original uploaded dataset is not modified when cleaning operations are performed.
- Correlation indicates statistical association, not necessarily causation.
- Public sharing should only be enabled when appropriate. Don't upload sensitive or confidential datasets.

---

**Developed as a project combining Intro to Computer Science and Intro to Data Science.**
