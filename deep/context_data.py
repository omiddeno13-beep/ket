# -*- coding: utf-8 -*-
"""Cross-country context indicators used in every country chapter.

Source: World Bank, World Development Indicators API (last updated 2026-12-16).
  mil_usd   MS.MIL.XPND.CD     military expenditure, current US$ bn (SIPRI)
  mil_gdp   MS.MIL.XPND.GD.ZS  military expenditure, % of GDP (SIPRI)
  mil_gov   MS.MIL.XPND.ZS     military expenditure, % of general government expenditure (SIPRI)
  personnel MS.MIL.TOTL.P1     armed forces personnel, incl. paramilitary (IISS), thousands
  le        SP.DYN.LE00.IN     life expectancy at birth, years
Fetched with mrnev=1 (most recent non-empty value). Keys are GDP ranks.
Taiwan (rank 22) is not covered by the World Bank; see its chapter file.
"""
# rank: (mil_usd, mil_gdp, mil_gov, mil_year, personnel_k, personnel_year, le, le_year)
CTX = {
    1:  (954.4, 3.12, 8.25, 2025, 1395, 2020, 78.9, 2024),
    2:  (335.5, 1.72, 5.12, 2025, 2535, 2020, 78.0, 2024),
    3:  (113.6, 2.27, 4.50, 2025, 183, 2020, 80.8, 2024),
    4:  (62.2, 1.41, 3.81, 2025, 261, 2020, 84.0, 2024),
    5:  (89.0, 2.35, 5.45, 2025, 153, 2020, 81.4, 2024),
    6:  (92.1, 2.30, 8.18, 2025, 3068, 2020, 72.2, 2024),
    7:  (68.0, 2.03, 3.53, 2025, 304, 2020, 83.0, 2024),
    8:  (190.4, 7.50, 19.83, 2025, 1454, 2020, 73.4, 2024),
    9:  (48.1, 1.89, 3.74, 2025, 338, 2020, 84.0, 2024),
    10: (23.9, 1.05, 2.20, 2025, 762, 2020, 76.0, 2024),
    11: (37.5, 1.63, 3.69, 2025, 72, 2020, 82.1, 2024),
    12: (47.8, 2.60, 10.79, 2025, 569, 2020, 83.6, 2024),
    13: (13.6, 0.74, 2.55, 2025, 341, 2020, 75.3, 2024),
    14: (35.3, 1.92, 4.89, 2025, 60, 2020, 83.1, 2024),
    15: (40.2, 2.13, 4.74, 2025, 199, 2020, 83.9, 2024),
    16: (30.0, 1.91, 5.86, 2025, 512, 2020, 77.4, 2024),
    17: (15.0, 1.04, 6.32, 2025, 676, 2020, 71.3, 2024),
    18: (28.9, 2.19, 4.84, 2025, 41, 2020, 82.0, 2024),
    19: (83.2, 6.48, 23.53, 2025, 282, 2020, 79.0, 2024),
    20: (7.6, 0.76, 2.36, 2025, 20, 2020, 84.4, 2024),
    21: (46.8, 4.50, 9.02, 2025, 189, 2020, 78.4, 2024),
    23: (14.5, 2.01, 3.67, 2025, 24, 2020, 82.3, 2024),
    24: (3.9, 0.56, 1.77, 2025, 103, 2020, 77.5, 2024),
    25: (48.3, 7.81, 17.83, 2025, 178, 2020, 83.2, 2024),
    26: (16.5, 2.47, 5.05, 2025, 15, 2020, 84.1, 2024),
    27: (1.55, 0.22, 0.93, 2025, 9, 2020, 83.0, 2024),
    28: (17.4, 3.05, 18.01, 2025, 59, 2020, 83.3, 2024),
    29: (22.8, 5.64, 17.04, 2014, 63, 2020, 83.1, 2024),
    30: (17.0, 3.28, 6.70, 2025, 25, 2020, 83.2, 2024),
    31: (6.35, 1.10, 2.00, 2025, 23, 2020, 82.0, 2024),
    32: (5.98, 1.04, 4.43, 2025, 455, 2020, 76.6, 2024),
    33: (14.5, 3.20, 9.29, 2025, 428, 2020, 77.9, 2024),
    34: (4.93, 1.04, 4.43, 2025, 136, 2020, 76.8, 2024),
    35: (10.5, 2.15, 9.93, 2025, 522, 2020, 74.7, 2024),
    36: (3.83, 0.81, 7.12, 2025, 227, 2020, 74.9, 2024),
    37: (6.38, 1.30, 5.40, 2025, 157, 2020, 69.9, 2024),
    38: (14.9, 3.25, 6.64, 2025, 15, 2020, 82.3, 2024),
    39: (3.17, 0.74, 2.19, 2025, 89, 2020, 66.3, 2024),
    40: (9.73, 2.28, 5.65, 2025, 128, 2020, 76.5, 2024),
}
WB_SOURCES = [
    "https://api.worldbank.org/v2/country/all/indicator/MS.MIL.XPND.GD.ZS?format=json&mrnev=1&per_page=300",
    "https://api.worldbank.org/v2/country/all/indicator/MS.MIL.XPND.CD?format=json&mrnev=1&per_page=300",
    "https://api.worldbank.org/v2/country/all/indicator/MS.MIL.XPND.ZS?format=json&mrnev=1&per_page=300",
    "https://api.worldbank.org/v2/country/all/indicator/MS.MIL.TOTL.P1?format=json&mrnev=1&per_page=300",
    "https://api.worldbank.org/v2/country/all/indicator/SP.DYN.LE00.IN?format=json&mrnev=1&per_page=300",
]
