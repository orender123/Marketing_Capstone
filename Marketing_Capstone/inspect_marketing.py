
import pandas as pd

# Load the marketing campaign dataset
df = pd.read_csv("data/capstone_marketing.csv")

# 1. Dataset dimensions
print("\n--- DATASET SHAPE ---")
print(df.shape)

# 2. First five rows
print("\n--- FIRST FIVE ROWS ---")
print(df.head())

# 3. Column information and data types
print("\n--- DATASET INFORMATION ---")
df.info()

# 4. Missing values
print("\n--- MISSING VALUES ---")
print(df.isnull().sum())

# 5. Descriptive statistics
print("\n--- DESCRIPTIVE STATISTICS ---")
print(df.describe(include="all").T)

# 6. Duplicate rows
print("\n--- DUPLICATE ROWS ---")
print(df.duplicated().sum())

# 7. Categories in text columns
print("\n--- TEXT COLUMN CATEGORIES ---")
text_columns = df.select_dtypes(include=["object", "string", "category"])

for column in text_columns.columns:
    print(f"\n{column}:")
    print(df[column].value_counts(dropna=False).head(30))

# 8. Negative values in numeric columns
print("\n--- NEGATIVE NUMERIC VALUES ---")
numeric_columns = df.select_dtypes(include="number")

for column in numeric_columns.columns:
    print(f"{column}: {(df[column] < 0).sum()} negative values")


#M13 - dataset obervations

#Dataset: Marketing Campaign Results
#File: capstone_marketing.csv

#1. the demensions of the dataset
#The dataset has 5,000 rows and 9 columns

#2. problem: missing values
#Date has missing values
#Region has 133 missing values
#Conversions has 89 missing values

#3. types of data
#date is stored as text instead of datetime
#spend is stored as text instead of numeric
#revenue is storeed as text instead of numeric.
#impressions and clicks are integers.
#conversions is a float.

#4. changing text categories
#channel has 35 unique values.
#There are many issues with spellings and capitalization (they change)
#Im specfically refering to when it says Social Media, social media,
#SOCIAL MEDIA, and Socail Media (changes throughout)
#paid search also has inconsistent capitalization

#campaign type cseems to have 4 categories such as:
#promotion, awareness, product launch, retargeting

#Region has 5 main categories such as:
#southeast, northeast, Midwest, west, southwest

#5. there are manyy duplicate rows (40 specfically)

#6. major problem: money formating
#spend and revenue have dollar signs and commas
#they are are both currently stored as text

#7. one thing I would check:
#the max conversion value is 9,999
#this is definetly something to look at
#negative amounts and impossible values should also be looked at

#8. intial cleaning:
#look at missing values
#change date into datetime format
#change spend and revenue into numeric values
#sfix inconsistent channel names (make one)
#look at and handle duplicate records
#check for impossible values
