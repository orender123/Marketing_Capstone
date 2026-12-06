import os
import pandas as pd
import matplotlib.pyplot as plt


#AI Disclosure: ChatGPT was used to assist with teaching how to write the Python code,
#debugging, data cleaning, 
#analysis, report organization, and presentation preparation.

#Business Questions:
#1. Which marketing channel has the highest click-through rate?
#2. Which campaign type generates the highest return on ad spend?
#3. Which region generates the most revenue?

#marketing data cleaned


# 1. load 
# load the original marketing dataset
df = pd.read_csv("data/capstone_marketing.csv")

print("ORIGINAL DATASET")
print("Shape:", df.shape)

# 2. clean
# keep track of cleaning results
print("\n--- STARTING DATA QUALITY CHECKS ---")

# 1. check and remove duplicates
duplicates = df.duplicated().sum()
print("Duplicate rows found:", duplicates)

# 2. clean up text columns
# remove extra spaces and standardize categories

def clean_text(series):
    return series.astype("string").str.strip()

for column in ["Channel", "Campaign Type", "Region"]:
    df[column] = clean_text(df[column])

# standardize channel names and fix all the known typos
channel_mapping = {
    "social media": "Social Media",
    "socail media": "Social Media",
    "paid search": "Paid Search",
    "paid serch": "Paid Search",
    "email": "Email",
    "display": "Display",
    "influencer": "Influencer",
    "television": "Television"
}

df["Channel"] = (
    df["Channel"].str.lower().map(channel_mapping)
    .fillna(df["Channel"])
)

# standardize campaign type names
campaign_mapping = {
    "promotion": "Promotion",
    "awareness": "Awareness",
    "product launch": "Product Launch",
    "retargeting": "Retargeting"
}

df["Campaign Type"] = (
    df["Campaign Type"].str.lower().map(campaign_mapping)
    .fillna(df["Campaign Type"])
)

# standardize region names
region_mapping = {
    "southeast": "Southeast",
    "northeast": "Northeast",
    "midwest": "Midwest",
    "west": "West",
    "southwest": "Southwest"
}

df["Region"] = (
    df["Region"].str.lower().map(region_mapping)
    .fillna(df["Region"])
)

# 3. fix missing values
print("\n--- MISSING VALUES BEFORE CLEANING ---")
print(df.isnull().sum())

# replace missing regions with unknown
df["Region"] = df["Region"].fillna("Unknown")

# 4. clean up dates
# change text dates into datetime values
original_dates = df["Date"].copy()
df["Date"] = pd.to_datetime(df["Date"], errors="coerce")

bad_dates = (
    original_dates.notna() & df["Date"].isna()
).sum()

missing_dates = df["Date"].isna().sum()

print("\nMissing or invalid dates:", missing_dates)
print("Invalid non-missing date entries:", bad_dates)

# remove rows that don't have a usable date
df = df.dropna(subset=["Date"])

# 5. clean up money colums
# remove dollar signs and commas before the conversion

for column in ["Spend", "Revenue"]:
    original_values = df[column].copy()

    cleaned_values = (
        df[column].astype("string")
        .str.replace("$", "", regex=False)
        .str.replace(",", "", regex=False)
        .str.strip()
    )

    df[column] = pd.to_numeric(
        cleaned_values, errors="coerce"
    )

    invalid_money = (
        original_values.notna() & df[column].isna()
    ).sum()

    print(f"{column} invalid money values:", invalid_money)

    # Negative financial values are flagged and set to missing.
    negative_money = (df[column] < 0).sum()
    print(f"{column} negative values:", negative_money)

    df.loc[df[column] < 0, column] = pd.NA

# 6. change numeric values
for column in ["Impressions", "Clicks", "Conversions"]:
    df[column] = pd.to_numeric(
        df[column], errors="coerce"
    )

# 7. check the negative counts
for column in ["Impressions", "Clicks", "Conversions"]:
    negative_count = (df[column] < 0).sum()
    print(f"{column} negative values:", negative_count)

    df.loc[df[column] < 0, column] = pd.NA

# 8. check the imposible values
# clicks should not exceed impressions
impossible_clicks = (
    (df["Clicks"] > df["Impressions"])
).sum()

print("Rows where clicks exceed impressions:", impossible_clicks)

# replace impossible click counts with missing values
df.loc[
    df["Clicks"] > df["Impressions"], "Clicks"
] = pd.NA

# conversions greater than clicks are flagged for review
suspicious_conversions = (
    df["Conversions"] > df["Clicks"]
).sum()

print(
    "Rows where conversions exceed clicks:",
    suspicious_conversions
)

# 9. remove all the duplicate rows
df = df.drop_duplicates()

# 10. the final cleaning result
print("\n--- CLEANING COMPLETE ---")

print("Final dataset shape:", df.shape)

print("\nRemaining missing values:")
print(df.isnull().sum())

print("\nFinal channel categories:")
print(df["Channel"].value_counts(dropna=False))

print("\nFinal campaign categories:")
print(df["Campaign Type"].value_counts(dropna=False))

print("\nFinal region categories:")
print(df["Region"].value_counts(dropna=False))


df.columns = df.columns.str.strip().str.lower().str.replace(" ", "_")


# 3. DERIVED COLUMNS
# Calculate monthly and quarterly periods from the campaign date
df["month"] = df["date"].dt.month
df["quarter"] = df["date"].dt.quarter

# 4. DESCRIPTIVE SUMMARY
print("\nDescriptive statistics:")
print(df.describe())

# BUSINESS QUESTIONS AND CHARTS 

os.makedirs("charts", exist_ok=True)

# 5. BUSINESS QUESTION 1:
# Which marketing channel has the highest click-through rate?
# Paid Search had the highest CTR at 4.01%.
channel_stats = df.groupby("channel").agg(
    clicks=("clicks", "sum"),
    impressions=("impressions", "sum")
)

channel_stats["ctr"] = (
    channel_stats["clicks"] / channel_stats["impressions"] * 100
)

print("\n--- QUESTION 1: CLICK-THROUGH RATE ---")
print(channel_stats.sort_values("ctr", ascending=False))

channel_stats["ctr"].sort_values().plot(kind="bar")
plt.title("Click-Through Rate by Marketing Channel")
plt.xlabel("Marketing Channel")
plt.ylabel("Click-Through Rate (%)")
plt.tight_layout()
plt.savefig("charts/channel_ctr.png", dpi=150)
plt.show()

# Finding: The channel with the highest CTR is the most effective
# at turning impressions into clicks.


# 6. BUSINESS QUESTION 2:
# Which campaign type generates the highest return on ad spend?
# Retargeting generated $2.34 in revenue for every $1 spent.

campaign_stats = df.groupby("campaign_type").agg(
    revenue=("revenue", "sum"),
    spend=("spend", "sum")
)

campaign_stats["roas"] = (
    campaign_stats["revenue"] / campaign_stats["spend"]
)

print("\n--- QUESTION 2: RETURN ON AD SPEND ---")
print(campaign_stats.sort_values("roas", ascending=False))

campaign_stats["roas"].sort_values().plot(kind="bar")
plt.title("Return on Ad Spend by Campaign Type")
plt.xlabel("Campaign Type")
plt.ylabel("Return on Ad Spend (ROAS)")
plt.tight_layout()
plt.savefig("charts/campaign_roas.png", dpi=150)
plt.show()

# Finding: The campaign type with the highest ROAS generates
# the most revenue per dollar spent.


# 7. BUSINESS QUESTION 3:
# Which region generates the most revenue?
# The Southeast generated the most revenue at $8,419,562.96.

region_revenue = df.groupby("region")["revenue"].sum()
region_revenue = region_revenue.sort_values()

print("\n--- QUESTION 3: REVENUE BY REGION ---")
print(region_revenue.sort_values(ascending=False))

region_revenue.plot(kind="bar")
plt.title("Total Revenue by Region")
plt.xlabel("Region")
plt.ylabel("Total Revenue ($)")
plt.tight_layout()
plt.savefig("charts/region_revenue.png", dpi=150)
plt.show()

# Finding: The region with the highest total revenue is the
# strongest revenue-generating region.

# 8. SAVE CLEAN DATA
df.to_csv("data/capstone_marketing_cleaned.csv", index=False)

print("\nCleaned dataset saved to:")
print("data/capstone_marketing_cleaned.csv")
