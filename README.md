# Stock Trade Profit Calculator

![Python](https://img.shields.io/badge/Python-3776AB?style=flat-square&logo=python&logoColor=white)
![PyQt6](https://img.shields.io/badge/PyQt6-41CD52?style=flat-square&logo=qt&logoColor=white)

Desktop app that answers one question: if you had bought this stock on one date and sold it on another, how much would you have made or lost?

![Main window with the inputs on the left and the results on the right](Assets/screenshot.png)

I built it for the HCI & GUI Programming module during my exchange semester at Griffith College Dublin (November 2026). It was graded 85%.

## How it works

Pick an asset, a quantity and two dates. The totals and the profit or loss update as soon as you change anything.

The table on the right runs the same trade on all 19 assets in the dataset and sorts them from best to worst, so you can see what else you could have bought.

A few interface choices:

- The result is written as a word and a sign as well as a colour, so it can be read without telling green from red.
- If the market was closed on the day you pick, a message names the date and asks for another one.
- The calendars only accept dates covered by the data, from 2 January 2020 to 2 February 2024.

## Run it

```bash
git clone https://github.com/ELuzmog/GC-EXCH-HGP-Stock-Trade-Calculator.git
cd GC-EXCH-HGP-Stock-Trade-Calculator
pip install -r requirements.txt
python StockTradeCalculator.py
```

## Files

| File | Content |
|---|---|
| `StockTradeCalculator.py` | The app: data loading, window and calculations |
| `Stock_Market_Dataset.csv` | Daily prices, provided with the assignment |
| `Assets/style.qss` | Qt stylesheet |

The starting template and the dataset come from the module.
