# Scoring and data provenance

## Files and model variables

The reviewed analysis workbook contains one row for each of 370 students. Columns A–AY contain 51 item scores. Columns AZ–BF contain the seven analysis variables. The prediction models used `gender`, `age`, `parents highest level of education`, `SE`, `PSC` and `EPA` as predictors, with the physical education course grade `AA` as the outcome. The item columns enter the models only through the three composite scores. `Variable_dictionary.csv` lists all 58 columns in worksheet order and maps each item to the corresponding section and item number in the reviewed study questionnaire.

The historical model-input CSV stored the scale totals used for correlations and prediction. All 2,590 values across the seven analysis variables in the reviewed workbook match the corresponding records and fields in that file. The comparison used the retained row order. The historical file also contained residence and academic major, which the reported models omitted. The author reports that the original questionnaire-platform export was not retained. The reviewed item columns are a later data version.

## Scoring the reviewed workbook

| Variable | Calculation or source | Observed range |
|---|---|---|
| `SE` | Sum `S1`–`S8`. Each course-specific self-efficacy item uses a five-point scale from strongly disagree to strongly agree. | 12–40 |
| `PSC` | Sum `P1`–`P40` in their stored scoring direction. The PSDQ-S questionnaire uses six response positions from false to true. | 90–235 |
| `EPA` | Multiply intensity (`EPA1`) by duration category minus one (`EPA2` − 1) and by frequency (`EPA3`). These items refer to activity outside formal physical education courses during the preceding month. | 1–80 |
| `AA` | Final PE course grade, measured in points on a 0–100 scale. The manuscript identifies university grading records as the source. The reviewed questionnaire also includes a blank grade field. The grade extract and the records linking grades to questionnaires were unavailable for independent verification. | 65–99 |

The workbook formulas reproduce the three model-input totals for all 370 records. For PSC, a comparison of the historical PSC item file (`PSC.sav`) with the subsequent combined SPSS working file shows reversal by `7 − response` for items 6, 9, 17, 21, 24, 25, 32, 39 and 40. All 31 other item columns retained their values across that step, including the negatively worded item 15. The reviewed workbook already contains the scored item columns. Its PSC formula therefore sums them directly. The surviving records establish this historical reversal step and the totals used for modelling. They do not establish the complete path from the original responses to every stored item value.

## Historical and reviewed versions of the item data

The SPSS reliability output dated 26 May 2025 used 51 items in the archived SPSS reliability input identified below. Comparison by row position with the reviewed workbook gives the following aggregate results.

| Scale | Differences between the May 2025 item file and the reviewed workbook | Consequence for the scale total |
|---|---|---|
| SE | Ten item values differ across four records, including five historical values outside the permitted range. All reviewed item values are integers from 1 to 5. | The sum of the eight items is the same in both versions for each of the 370 records. |
| PSC | Four item values differ across three records. All reviewed item values are integers from 1 to 6. | The revised item sums match the saved model-input totals for all three records. |
| EPA | All 1,110 component values match across the two versions. All are integers from 1 to 5. | The PARS-3 formula reproduces the saved model-input values for all 370 records. |

These comparisons identify where the versions differ. The original responses and an independent record substantiating the later item values were unavailable for verification.

Cronbach’s α was calculated separately from the eight SE items, the 40 scored PSC items and the three EPA components. Each analysis included 370 complete cases. For a scale with *k* items, the calculation was `k/(k − 1) × [1 − (sum of the item variances)/(variance of their unweighted sum)]`. The EPA reliability calculation uses all three component codes directly. The multiplicative EPA score is used for modelling.

| Scale | Historical SPSS input (α, 9 decimals) | Reviewed workbook (α, 9 decimals) | Earlier manuscript (`1847e28`) | Current manuscript (`b2c233b`) |
|---|---:|---:|---:|---:|
| SE | 0.946585926 | 0.947574582 | 0.947 | 0.948 |
| PSC | 0.959954140 | 0.960010937 | 0.960 | 0.960 |
| EPA | 0.737419803 | 0.737419803 | 0.737 | 0.737 |

## Completeness, screening and model transformations

All 58 fields are complete. One pair of rows has identical values across the seven model variables. In the historical nine-column file both residence and major differ for that pair. Both records were retained. For age, SE, PSC, EPA and AA, the screening rule checked each variable separately for values below Q1 − 1.5 × IQR or above Q3 + 1.5 × IQR. It flagged no observations.

The fixed split contains 296 training records and 74 test records (random seed 42). The models used one-hot encoding for gender and parental education. For prediction, age and the three scale scores were standardised using training-set means and standard deviations in linear regression, random forest, support vector regression, decision tree and multilayer perceptron models. In the generalised additive model, age was standardised and entered linearly. Each scale total was transformed using its training minimum and maximum for the spline terms. Preprocessing for GAM penalty selection was fitted within each training fold. The adjusted linear model used original measurement units, with female and Bachelor’s Degree Education as the reference categories. AA remained in grade points throughout.

## File identifiers

The SHA-256 values identify the exact files regardless of their local names. The English filenames in the code examples are aliases. Renaming a file without resaving it preserves its checksum.

| File | SHA-256 |
|---|---|
| Reviewed analysis workbook (first worksheet, 58 columns) | `a58289d4a06217fe9c2753537d1b37861429ac990fd96a0bc29fd23e577eafeb` |
| Reviewed study questionnaire (Word document) | `587f6b1bcae0594788bdf93eb0a4cead476fc7f4d95055c9441b66d72963fd0a` |
| Historical model input (nine-column CSV) | `8e8b1164b2ab3cfa456d41dc8f9b45cf7b47fa51f2163648483f748f9d941bae` |
| Historical reliability input (May 2025 SPSS data file) | `8b3c099bda07dce8785b6701bcbfbd6f22a4bcfbf0b4fb39d120e51afbfc91b3` |
