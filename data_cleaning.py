import pandas as pd
import matplotlib.pyplot as plt

df = pd.read_csv("tableA.csv")

columns = ["ID", "title", "score", "chapters", "volumes", "publication_year"]
total_rows = len(df)

for each in columns:
    missing_count = df[each].isna().sum()
    missing_precentage = (missing_count / total_rows) * 100
    print(f"{each}: {missing_count} out of {total_rows} missing ({missing_precentage:.2f}%)")

textual_columns = "title"

lengths = df[textual_columns].dropna().apply(len)

avg_lengths = lengths.mean()
min_length = lengths.min()
max_length = lengths.max()


print(f"\nAverage length of textual columns: {avg_lengths:.2f}")
print(f"Minimum length of textual columns: {min_length}")
print(f"Maximum length of textual columns: {max_length}")

outlier_columns = ["score", "chapters", "volumes", "publication_year"]

for each in outlier_columns:
    Q1= df[each].quantile(0.25)
    Q3= df[each].quantile(0.75)
    IQR = Q3 - Q1

    lower_bound = Q1 - 1.5 * IQR
    upper_bound = Q3 + 1.5 * IQR

    outliers = df[(df[each] < lower_bound) | (df[each] > upper_bound)]
    print(f"\nOutliers in {each}:")
    print(outliers[[each]])

    plt.figure(figsize=(10, 6))
    plt.hist(df[[each]].dropna(), bins=30, color="skyblue", edgecolor="black")

    plt.title(f"Distribution of {each}")
    plt.xlabel(each)
    plt.ylabel("Frequency")

    plt.show()


    