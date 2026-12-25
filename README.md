This project involved creating a FinTrack: Personal Budget & Expense Tracker. This FinTrack allows you to track you expenses such as setting budgets, viewing your transactions, and tracking your income. The programmaming language used is fully Python, and is terminal-based.

There were many features implemented such as  1 & 2 (load/view): allows you to view and load your transactions, 3 (adding transactions): allows you to input what your transaction is, in what category, how much, and whether it's a withdrawal or a deposit, which all has input validation. Additionally each transaction is formatted to be date(MM/DD/YYYY), description, category, and amount. This means negatives represent expenses and positives represent income or refunds. 4 (category summaries): which shows a summary of what transactins have been made in that specific category and whether you're within your budget or not, 5 (monthly spending matrix): which shows how much is spent each month, 6 (setting budget limit): where you can set a monthly budget for a specific category, 7 (find refund/purchase matches): which uses a two-pointer technique to find two purchases and refunds that cancel eachother out, 8 (search transaction): using recursion it allows you to search for a certain transaction by its date, 9 (exporting a report to file): this allows you to save your category summary and monthly spending matrix to a new file, and 10 & 11 & 12 (saving/loading/quitting a session): this allows you to save your transactions and budgets, restore saved data, and exit the program.

To run this program, Python 3 needs to be installed onto the device being used. You need to download the project files. 'FinTrack.py' and 'ransactions.txt' need to be in the same folder to work. Open both FinTrack.py and transactions.txt in the same folder, open a terminal in that folder and run python3 FinTrack.py. In order to run, type 'python3 FinTrack.py' so your device knows you're using python 3 and the specific FinTrack file you downloaded. When you do 12, menu options will appear which show you can you can add, change, and search, which are the features spoken about in the second paragraph. 

A few known limitations are the names used for categories, it has to be specific and use "Food" or "Groceries" rather "food" and "groceries". So the difference between uppercase and lowercase are treated as different categories. You may use lower case, but if it's a certain catgeory the rest need to be labled the same to be consistent and match. 

# Project Demos
This shows eight transactions being loaded and viewed
![Loading and viewing transactions](<demos/01 load and view demo.png>)

This shows a 40 dollar budget being set, and showing that some of the monthly transactions go overbudget or not
![Budget summary](<demos/02 budget summary demo .png>)

This shows transactions being organized by categories and months using a 2D list
![Monthly spending matrix](<demos/03 monthly matrix demo .png>)

This shows the matching opposite transaction amounts
![Refund and purchase matching](<demos/04 refund matching demo.png>)

This shows the searching transactions by specific dates
![Recursive binary search by date](<demos/05 date search demo.png>)

This shows transactions and budget limits being saved to a file
![Saving the session](<demos/06 save session demo.png>)

This shows transactions being restored after restarting the program
![Loading the saved session](<demos/07 load session demo.png>)

This shows previously saved budget limits being successfully restored
![Successfully restored budget limits](<demos/08 restored budget demo.png>)

This shows invalid inputs being rejected before being able to add a transaction
![Adding a transaction and input validation](<demos/09 transaction adding and input validation demo.png>)

This shows a report being successfully exported to a text file
![Exporting a report to a text file](<demos/10 export report demo.png>)

This shows the exported file having category totals, budget summaries, and the monthly matrix
![Full exported FinTrack report](<demos/11 full exported demo report.png>)




