# 付録E 検査値の項目と基準範囲

出典：frontend/src/constants/options.ts（LAB_* 定数）。基準範囲は男女共通。範囲外は入力欄をピンク表示（isAbnormal）。

| 定数 | キー | 項目名 | 単位 | 下限 | 上限 |
|---|---|---|---|---|---|
| LAB_CHEM_1 | AST | AST | U/L | 13 | 30 |
| LAB_CHEM_1 | ALT | ALT | U/L | 7 | 30 |
| LAB_CHEM_1 | LDH | LDH | U/L | 124 | 222 |
| LAB_CHEM_1 | ALP | ALP | U/L | 38 | 113 |
| LAB_CHEM_1 | GGT | γ-GTP | U/L | 9 | 64 |
| LAB_CHEM_1 | TB | T-B | mg/dL | 0.4 | 1.5 |
| LAB_CHEM_1 | DB | D-B | mg/dL | 0 | 0.4 |
| LAB_CHEM_1 | Alb | Alb | g/dL | 4.1 | 5.1 |
| LAB_CHEM_1 | Cr | Cr | mg/dL | 0.46 | 1.07 |
| LAB_CHEM_1 | GFR | GFR | mL/min | 60 |  |
| LAB_CHEM_1 | UA | UA | mg/dL | 2.6 | 7 |
| LAB_CHEM_1 | Na | Na | mEq/L | 138 | 145 |
| LAB_CHEM_1 | K | K | mEq/L | 3.6 | 4.8 |
| LAB_CHEM_1 | Cl | Cl | mEq/L | 101 | 108 |
| LAB_CHEM_1 | Ca | Ca | mg/dL | 8.8 | 10.1 |
| LAB_CHEM_1 | CRP | CRP | mg/dL | 0 | 0.14 |
| LAB_CHEM_2 | TnI | トロポニンI | ng/mL | 0 | 0.026 |
| LAB_CHEM_2 | TnT | トロポニンT | ng/mL | 0 | 0.014 |
| LAB_CHEM_2 | FBS | FBS | mg/dL | 73 | 109 |
| LAB_CHEM_2 | HbA1c | HbA1c(NGSP) | % | 4.9 | 6 |
| LAB_CHEM_2 | Insulin | Insulin | μU/mL | 1.7 | 10.4 |
| LAB_CHEM_2 | BNP | BNP | pg/mL | 0 | 18.4 |
| LAB_CHEM_2 | HANP | HANP | pg/mL | 0 | 43 |
| LAB_CHEM_2 | TG | TG | mg/dL | 40 | 149 |
| LAB_CHEM_2 | HDL | HDL | mg/dL | 40 |  |
| LAB_CHEM_2 | LDL | LDL | mg/dL | 0 | 119 |
| LAB_CHEM_3 | MDALDL | MDA-LDL | U/L |  |  |
| LAB_CHEM_3 | NEFA | NEFA | mEq/L |  |  |
| LAB_CHEM_3 | DHLA | ジホモ-G | μg/mL |  |  |
| LAB_CHEM_3 | AA | アラキドン | μg/mL |  |  |
| LAB_CHEM_3 | EPA | エイコサペ | μg/mL |  |  |
| LAB_CHEM_3 | DHA | ドコサヘキ | μg/mL |  |  |
| LAB_CHEM_3 | EPAAA | EPA/AA |  |  |  |
| LAB_CHEM_3 | AcAc | アセト酢 | μmol/L |  |  |
| LAB_CHEM_3 | BOHB | 3-ヒドロ | μmol/L |  |  |
| LAB_CHEM_3 | TKetone | 総ケトン | μmol/L |  |  |
| LAB_CBC | WBC | WBC | /μL | 3300 | 8600 |
| LAB_CBC | RBC | RBC | 万/μL | 386 | 492 |
| LAB_CBC | Hb | Hb | g/dL | 11.6 | 16.8 |
| LAB_CBC | Ht | Ht | % | 35.1 | 48.6 |
| LAB_CBC | Plt | Plt | 万/μL | 15.8 | 34.8 |
| LAB_CBC | MCV | MCV | fL | 83.6 | 98.2 |
| LAB_CBC | Neut | Neut | % |  |  |
| LAB_CBC | Lymph | Lymph | % |  |  |
| LAB_CBC | PTINR | PT-INR |  | 0.85 | 1.15 |
| LAB_CBC | APTT | APTT | 秒 | 24 | 34 |
| LAB_CBC | Fib | Fib | mg/dL | 200 | 400 |
| LAB_CBC | DD | D-dimer | μg/mL | 0 | 1 |
| LAB_ENDO | TSH | TSH | μIU/mL | 0.5 | 5 |
| LAB_ENDO | FT3 | FT3 | pg/mL | 2.3 | 4 |
| LAB_ENDO | FT4 | FT4 | ng/dL | 0.9 | 1.7 |
| LAB_ENDO | Cortisol | コルチゾール | μg/dL |  |  |
| LAB_ENDO | ACTH | ACTH | pg/mL |  |  |
| LAB_ENDO | Aldo | アルドステロン | pg/mL |  |  |
| LAB_ENDO | PRA | レニン活性 | ng/mL/h |  |  |
| LAB_ENDO | UProt | 尿蛋白 |  |  |  |
| LAB_ENDO | UGlu | 尿糖 |  |  |  |
| LAB_ENDO | UOB | 尿潜血 |  |  |  |
| LAB_ENDO | UACR | 尿Alb/Cr | mg/gCr | 0 | 30 |
| LAB_DISCHARGE | AST | AST | U/L | 13 | 30 |
| LAB_DISCHARGE | ALT | ALT | U/L | 7 | 30 |
| LAB_DISCHARGE | LDH | LDH | U/L | 124 | 222 |
| LAB_DISCHARGE | CK | CK | U/L | 59 | 248 |
| LAB_DISCHARGE | Cr | Cr | mg/dL | 0.46 | 1.07 |
| LAB_DISCHARGE | GFR | GFR | mL/min | 60 |  |
| LAB_DISCHARGE | Hb | Hb | g/dL | 11.6 | 16.8 |
| LAB_DISCHARGE | BNP | BNP | pg/mL | 0 | 18.4 |
| LAB_DISCHARGE | LDL | LDL | mg/dL | 0 | 119 |
| LAB_DISCHARGE | HDL | HDL | mg/dL | 40 |  |
| LAB_DISCHARGE | TG | TG | mg/dL | 40 | 149 |
| LAB_DISCHARGE | HbA1c | HbA1c | % | 4.9 | 6 |
| LAB_DISCHARGE | CRP | CRP | mg/dL | 0 | 0.14 |
| LAB_GAS | pH | pH |  | 7.35 | 7.45 |
| LAB_GAS | pCO2 | pCO2 | mmHg | 35 | 45 |
| LAB_GAS | pO2 | pO2 | mmHg | 80 | 100 |
| LAB_GAS | HCO3 | HCO3 | mEq/L | 22 | 26 |
| LAB_GAS | BE | BE | mEq/L | -2 | 2 |
| LAB_GAS | SaO2 | SaO2 | % | 95 |  |
| LAB_GAS | SvO2 | SvO2 | % | 60 | 80 |
| LAB_GAS | Lac | Lactate | mmol/L | 0 | 2 |
| LAB_GAS | ACT | ACT | 秒 |  |  |
| LAB_GAS | AQT_TnT | AQT TnT | ng/mL | 0 | 0.014 |
| LAB_GAS | AQT_CKMB | AQT CK-MB | ng/mL |  |  |
| LAB_LEGACY | TC | T-Cho | mg/dL | 142 | 248 |
| LAB_LEGACY | ApoA1 | ApoA1 | mg/dL |  |  |
| LAB_LEGACY | ApoB | ApoB | mg/dL |  |  |
| LAB_LEGACY | Lpa | Lp(a) | mg/dL | 0 | 30 |
| LAB_LEGACY | RLP | RLP-C | mg/dL |  |  |
| LAB_LEGACY | hsCRP | hs-CRP | mg/dL |  |  |
| LAB_LEGACY | CK | CK | U/L | 59 | 248 |
| LAB_LEGACY | CKMB | CK-MB | U/L | 0 | 12 |
