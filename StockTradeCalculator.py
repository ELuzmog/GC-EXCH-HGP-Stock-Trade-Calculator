# Stock Trade Profit Calculator - HGP Assignment 1
# Joseph Pham

# References :
# - Qt for Python documentation (QCalendarWidget, QSpinBox, QTableWidget, QAbstractItemView, QHeaderView, QDate, QLocale, QApplication.setStyle): https://doc.qt.io/qtforpython-6/modules.html
# - Sorting a list with a key in Python: https://docs.python.org/3/howto/sorting.html
# - Unpacking a tuple into arguments with *, used in QDate(*...): https://docs.python.org/3/tutorial/controlflow.html#unpacking-argument-lists

import sys
# Adjust the modules and classes based on your needs. Some of these are suggestion.
# Don't include any modules or classes not in use in the final output.
from PyQt6.QtWidgets import (QApplication, QDialog, QLabel, QComboBox, QSpinBox, QCalendarWidget, QGroupBox, QTableWidget, QTableWidgetItem, QAbstractItemView, QHeaderView, QHBoxLayout, QVBoxLayout, QGridLayout)
from PyQt6.QtCore import QDate, QLocale
from datetime import datetime
import csv


class StockTradeProfitCalculator(QDialog):
    '''
    Main window of the Stock Trade Profit Calculator:

    the user picks a stock, a quantity, a purchase date and a sell date
    the window then shows the purchase total, the sell total and the profit or loss
    additional feature: a table that compares every stock in the dataset for the same dates and quantity, sorted from the best to the worst result

    Structure (MVC idea from week 3):
    - Model: make_data() and string_date_into_tuple() load the CSV into a dictionary
    - View: the widgets and layouts created in __init__()
    - Controller: updateUi() reacts to the signals and updates the view
    '''

    def __init__(self):
        '''
        initialises the main window
        loads the stock data from the CSV, sets the default dates, creates and configures every widget, places them in layouts (inputs on the left, results on the right), connects the signals to updateUi() and shows the first result with the default values
        '''
        super().__init__()

        # setting up dictionary of Stocks
        self.data = self.make_data()

        # eg, Check if 'Amazon' exists, if not, handle it gracefully
        if 'Amazon' in self.data:
            self.sellCalendarDefaultDate = QDate(*sorted(self.data['Amazon'].keys())[-1])
            self.firstAvailableDate = QDate(*sorted(self.data['Amazon'].keys())[0])
        else:
            print("Amazon not found in the dataset. Available stocks:", self.data.keys())
            self.sellCalendarDefaultDate = QDate.currentDate() # default to the current date
            self.firstAvailableDate = QDate.currentDate()



        # purchase date by default: two weeks before the most recent date
        self.buyCalendarDefaultDate = self.sellCalendarDefaultDate.addDays(-14)



        # label placed next to the combo box (step 1 of the task)
        self.stockLabel = QLabel("Stock:")



        # combo box with every stock of the CSV, in alphabetical order
        self.stockComboBox = QComboBox()
        self.stockComboBox.addItems(sorted(self.data.keys()))
        self.stockComboBox.setCurrentText("Amazon")



        # two calendars with the same settings (steps 2 and 3 of the task)
        self.buyCalendar = QCalendarWidget()
        self.sellCalendar = QCalendarWidget()
        for calendar in (self.buyCalendar, self.sellCalendar):
            calendar.setGridVisible(True)
            # the user can only pick dates that exist in the dataset range
            calendar.setMinimumDate(self.firstAvailableDate)
            calendar.setMaximumDate(self.sellCalendarDefaultDate)



        # whole numbers only, no zero or negative quantity possible
        self.quantityLabel = QLabel("Quantity (units):")
        self.quantitySpinBox = QSpinBox()
        self.quantitySpinBox.setRange(1, 100000)
        self.quantitySpinBox.setValue(10)



        # "-" is shown until a valid result is calculated
        self.purchaseTotalLabel = QLabel("Purchase total: -")



        self.sellTotalLabel = QLabel("Sell total: -")



        # the profit is the main result: bigger font set in style.qss with its object name
        self.profitLabel = QLabel("Profit: -")
        self.profitLabel.setObjectName("profitLabel")

        # label used to show error messages to the user (styled in style.qss)
        self.messageLabel = QLabel("")
        self.messageLabel.setObjectName("messageLabel")
        self.messageLabel.setWordWrap(True)

        # additional feature: table comparing every stock for the same dates and quantity
        self.compareTable = QTableWidget()
        self.compareTable.setColumnCount(4)
        self.compareTable.setHorizontalHeaderLabels(["Stock", "Purchase total", "Sell total", "Profit / Loss"])
        self.compareTable.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers) # read only
        self.compareTable.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.compareTable.verticalHeader().setVisible(False)
        # columns fit their content, the last one fills the remaining space
        self.compareTable.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.ResizeToContents)
        self.compareTable.horizontalHeader().setStretchLastSection(True)




        # default selection: purchase two weeks before the most recent date, sell on the most recent date
        self.buyCalendar.setSelectedDate(self.buyCalendarDefaultDate)
        self.sellCalendar.setSelectedDate(self.sellCalendarDefaultDate)

        # layout: each step of the task is in its own group box
        tradeGroup = QGroupBox("1. Choose a stock and a quantity")
        tradeLayout = QGridLayout()
        tradeLayout.addWidget(self.stockLabel, 0, 0)
        tradeLayout.addWidget(self.stockComboBox, 0, 1)
        tradeLayout.addWidget(self.quantityLabel, 1, 0)
        tradeLayout.addWidget(self.quantitySpinBox, 1, 1)
        tradeGroup.setLayout(tradeLayout)

        buyGroup = QGroupBox("2. Purchase date")
        buyLayout = QVBoxLayout()
        buyLayout.addWidget(self.buyCalendar)
        buyGroup.setLayout(buyLayout)

        sellGroup = QGroupBox("3. Sell date")
        sellLayout = QVBoxLayout()
        sellLayout.addWidget(self.sellCalendar)
        sellGroup.setLayout(sellLayout)

        resultsGroup = QGroupBox("Results")
        resultsLayout = QVBoxLayout()
        resultsLayout.addWidget(self.purchaseTotalLabel)
        resultsLayout.addWidget(self.sellTotalLabel)
        resultsLayout.addWidget(self.profitLabel)
        resultsLayout.addWidget(self.messageLabel)
        resultsGroup.setLayout(resultsLayout)

        compareGroup = QGroupBox("Compare all stocks (same dates and quantity)")
        compareLayout = QVBoxLayout()
        compareLayout.addWidget(self.compareTable)
        compareGroup.setLayout(compareLayout)

        # inputs on the left, results on the right
        leftColumn = QVBoxLayout()
        leftColumn.addWidget(tradeGroup)
        leftColumn.addWidget(buyGroup)
        leftColumn.addWidget(sellGroup)

        rightColumn = QVBoxLayout()
        rightColumn.addWidget(resultsGroup)
        rightColumn.addWidget(compareGroup)

        mainLayout = QHBoxLayout()
        mainLayout.addLayout(leftColumn)
        mainLayout.addLayout(rightColumn)
        self.setLayout(mainLayout)



        # connected after the default values, so updateUi is not called too early
        self.stockComboBox.currentIndexChanged.connect(self.updateUi)
        self.quantitySpinBox.valueChanged.connect(self.updateUi)
        self.buyCalendar.selectionChanged.connect(self.updateUi)
        self.sellCalendar.selectionChanged.connect(self.updateUi)



        # window title and starting size
        self.setWindowTitle("Stock Trade Profit Calculator")
        self.resize(1100, 750)



        # first calculation with the default values
        self.updateUi()

    def updateUi(self):
        '''
        slot connected to the stock, quantity and calendar signals
        updates the UI when control values are changed; should also be called when the app initializes
        reads the controls, checks that the dates and the stock can be used, calculates the purchase total, the sell total and the profit or loss, then updates the result labels and the comparison table
        if a value cannot be used, an error message is shown instead
        '''
        try:


            # read the current values of all the controls
            stock = self.stockComboBox.currentText()
            quantity = self.quantitySpinBox.value()
            buy_qdate = self.buyCalendar.selectedDate()
            sell_qdate = self.sellCalendar.selectedDate()

            # the dictionary uses (year, month, day) tuples as keys
            buy_date = (buy_qdate.year(), buy_qdate.month(), buy_qdate.day())
            sell_date = (sell_qdate.year(), sell_qdate.month(), sell_qdate.day())

            # check the inputs before calculating: message explains the problem and how to fix it
            if stock not in self.data:
                self.showError("No stock data loaded. Make sure Stock_Market_Dataset.csv is in the same folder as the app")
                return
            if sell_qdate < buy_qdate:
                self.showError("The sell date is before the purchase date. Please choose a later sell date")
                return
            if buy_date not in self.data[stock]:
                self.showError(f"No price on {buy_qdate.toString('dddd d MMMM yyyy')} (market closed). Please choose another purchase date")
                return
            if sell_date not in self.data[stock]:
                self.showError(f"No price on {sell_qdate.toString('dddd d MMMM yyyy')} (market closed). Please choose another sell date")
                return



            # totals for the chosen quantity, then the difference between them
            purchase_total = self.data[stock][buy_date] * quantity
            sell_total = self.data[stock][sell_date] * quantity
            profit = sell_total - purchase_total



            # 2 decimals and thousands separators
            self.purchaseTotalLabel.setText(f"Purchase total: ${purchase_total:,.2f}")
            self.sellTotalLabel.setText(f"Sell total: ${sell_total:,.2f}")

            # colour + word + sign, so the result does not depend on colour alone
            if profit > 0:
                self.profitLabel.setText(f"Profit: {self.formatProfit(profit)}")
                self.profitLabel.setStyleSheet("color: #1b7f3b;")
            elif profit < 0:
                self.profitLabel.setText(f"Loss: {self.formatProfit(profit)}")
                self.profitLabel.setStyleSheet("color: #c62828;")
            else:
                self.profitLabel.setText("No profit or loss: $0.00")
                self.profitLabel.setStyleSheet("color: black;")

            # no error: clear the old message and refresh the comparison table
            self.messageLabel.setText("")
            self.updateCompareTable(buy_date, sell_date, quantity)

        except Exception as error:
            print(f"Error in updateUi: {error}")
            # also tell the user, instead of only printing in the terminal
            self.showError("Something went wrong with the calculation. Please try other values")

    def updateCompareTable(self, buy_date, sell_date, quantity):
        '''
        Additional feature: fills the table with every stock for the same dates and quantity
        :param buy_date: purchase date as a (year, month, day) tuple
        :param sell_date: sell date as a (year, month, day) tuple
        :param quantity: number of units bought
        '''
        rows = []
        for stock in self.data:
            prices = self.data[stock]
            if buy_date in prices and sell_date in prices:
                purchase_total = prices[buy_date] * quantity
                sell_total = prices[sell_date] * quantity
                rows.append([stock, purchase_total, sell_total, sell_total - purchase_total])

        # sort the list by profit (index 3), best result first
        rows.sort(key=lambda row: row[3], reverse=True)

        self.compareTable.setRowCount(len(rows))
        for index, row in enumerate(rows):
            self.compareTable.setItem(index, 0, QTableWidgetItem(row[0]))
            self.compareTable.setItem(index, 1, QTableWidgetItem(f"${row[1]:,.2f}"))
            self.compareTable.setItem(index, 2, QTableWidgetItem(f"${row[2]:,.2f}"))
            self.compareTable.setItem(index, 3, QTableWidgetItem(self.formatProfit(row[3])))
            # highlight the stock chosen in the combo box
            if row[0] == self.stockComboBox.currentText():
                self.compareTable.selectRow(index)

    def showError(self, message):
        '''
        shows an error message in the results area and clears the old results
        :param message: text explaining the problem and how to fix it
        '''
        self.purchaseTotalLabel.setText("Purchase total: -")
        self.sellTotalLabel.setText("Sell total: -")
        self.profitLabel.setText("Profit: -")
        self.profitLabel.setStyleSheet("color: black;")
        self.messageLabel.setText(message)
        self.compareTable.setRowCount(0)

    def formatProfit(self, amount):
        '''
        formats a profit or a loss as text with its sign, e.g. +$12.50 or -$3.00
        :param amount: the profit (positive) or the loss (negative)
        :return: the formatted string
        '''
        if amount < 0:
            return f"-${abs(amount):,.2f}"
        return f"+${amount:,.2f}"            

    def make_data(self):
        '''
        This code reads the stock market CSV file and generates a dictionary structure.
        :return: a dictionary of dictionaries
        '''
        data = {}

        try:
            with open('Stock_Market_Dataset.csv', mode='r') as file:
                reader = csv.DictReader(file)
                stock_names = reader.fieldnames[1:]  # All columns except 'Date' are stock names

                for row in reader:
                    date_string = row['Date']
                    date_tuple = self.string_date_into_tuple(date_string)

                    for stock in stock_names:
                        price = row[stock].replace(',', '')
                        try:
                            price = float(price)
                        except ValueError:
                            price = 0.0

                        if stock not in data:
                            data[stock] = {}

                        data[stock][date_tuple] = price

            print("Data loaded successfully.")
            print(f"Stocks available: {stock_names}")  # Debugging: Print all available stock names

        except Exception as error:
            print(f"Error reading data: {error}")
        return data

    def string_date_into_tuple(self, date_string):
        '''
        Converts a date in string format (e.g., "31-01-2024" or "2/1/2024", day first) into a tuple (year, month, day)
        :param date_string: the date as text, read from the 'Date' column of the CSV
        :return: tuple representing the date, or None if the date is invalid
        '''
        try:
            if '-' in date_string:
                date_obj = datetime.strptime(date_string, "%d-%m-%Y")
            else:
                date_obj = datetime.strptime(date_string, "%d/%m/%Y") # changed from "%m/%d/%Y": the CSV is day first (e.g. "1/2/2024" = 1 February 2024)
            return date_obj.year, date_obj.month, date_obj.day
        except ValueError:
            print(f"Error parsing date: {date_string}")
            return None



if __name__ == '__main__':

    app = QApplication(sys.argv)

    # Fusion style: the app looks the same on every computer and follows the stylesheet fully
    app.setStyle("Fusion")

    # English calendars (month and day names), whatever the language of the computer
    QLocale.setDefault(QLocale(QLocale.Language.English, QLocale.Country.Ireland))

    # Load the external stylesheet (the app still works without it)
    try:
        with open("Assets/style.qss", "r") as file:
            app.setStyleSheet(file.read())
    except FileNotFoundError:
        print("Stylesheet Assets/style.qss not found, default style used")

    stock_calculator = StockTradeProfitCalculator()
    stock_calculator.show()
    
    sys.exit(app.exec())



