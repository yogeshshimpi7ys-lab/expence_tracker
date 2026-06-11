from flask import Flask , render_template,request,redirect,url_for,jsonify
import sqlite3
from datetime import datetime

# my first project

# creating the database
app = Flask(__name__)
def init_db():
    conn = sqlite3.connect('expenses.db')
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS expenses
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  description TEXT NOT NULL,
                  category TEXT NOT NULL,             
                  amount REAL NOT NULL,
                  date TEXT NOT NULL
                  )''')
    conn.commit()
    conn.close()

    # show all expenses
@app.route('/')
def index():
    conn = sqlite3.connect('expenses.db')
    c = conn.cursor()
    c.execute("SELECT * FROM expenses order by id asc")
    expenses = c.fetchall()
    total = sum([row[3] for row in expenses])
    conn.close()
    return render_template('index.html', expenses=expenses ,  total=total)


# add new expense
@app.route('/add', methods=['POST'])
def add_expense():
    description = request.form.get('description')
    category = request.form.get('category')
    amount = request.form.get('amount')
    date = request.form.get("date") or datetime.now().strftime("%Y-%m-%d")

    if description and category and amount:
        conn = sqlite3.connect('expenses.db')
        c = conn.cursor()
        c.execute("INSERT INTO expenses (description, category, amount, date) values (?, ?, ?, ?)", 
                  (description, category, float(amount), date))
        conn.commit()
        conn.close()

    return redirect(url_for('index'))
    
# delete record from table
@app.route('/delete/<int:expense_id>', methods=['POST', 'GET'])
def delete_expense(expense_id):
    conn = sqlite3.connect('expenses.db')
    c = conn.cursor()
    c.execute("DELETE FROM expenses WHERE id = ?", (expense_id,))
    conn.commit()
    conn.close()
    return redirect(url_for('index'))

# filter by custom range

# filter by year , quater , month day,today

@app.route('/filter', methods=['GET', 'POST'])
def filter_expenses():
    conn = sqlite3.connect('expenses.db')
    c = conn.cursor()
    filter_type = request.args.get('type')
    title = ''
# predefined filter (day/month/year/quater)
    if filter_type == "day" :
         today = datetime.now().strftime("%Y-%m-%d")   
         c.execute("SELECT * FROM expenses WHERE date = ?", (today,))
         title = f'Expensens for Today ({today})'
    elif filter_type == "month": 
         month = datetime.now().strftime("%Y-%m")
         c.execute("SELECT * FROM expenses WHERE strftime('%Y-%m', date) = ?", (month,))
         title = f'Expensens for This Month ({month})'
    elif filter_type == "year":
        year = datetime.now().strftime("%Y")
        c.execute("SELECT * FROM expenses WHERE strftime('%Y', date) = ?", (year,))
        title = f'Expensens for This Year ({year})'
    elif filter_type == "quater":
        month = datetime.now().month
        year = datetime.now().strftime("%Y")
        if month in [1, 2, 3]:
           start , end = 1,3
           q= "Q1"
        elif month in [4, 5, 6]:
            start , end = 4,6
            q= "Q2"
        elif month in [7, 8, 9]:
            start , end = 7,9
            q= "Q3"
        else:
            start , end = 10,12
            q= "Q4"
        c.execute("SELECT * FROM expenses WHERE strftime('%Y', date) = ? AND Cast(strftime('%m', date) as integer) BETWEEN ? AND ?", (year, strat, end))
        title = f'Expensens for  Quater ({q} {year})'


# custom date range filter (post from)
 
    elif  request.method == "POST":
        from_date = request.form.get('from_date')
        to_date = request.form.get('to_date')
        if from_date and to_date:
            c.execute("SELECT * FROM expenses WHERE date BETWEEN ? AND ? ORDER BY date DESC", (from_date, to_date))
            title = f'Expensens from {from_date} to {to_date}'
        else:
            c.execute("SELECT * FROM expenses ORDER BY date DESC")
            title = 'All Expenses'
    else:
        c.execute("SELECT * FROM expenses ORDER BY id  asc")
        title = 'All Expenses'  
    expenses = c.fetchall()
    total = sum([row[3] for row in expenses])
    conn.close()
    return render_template('index.html', expenses=expenses,title=title,total=total)  

# ----------Chart Data ----------------

@app.route('/chart-data')
def chart_data():
    conn = sqlite3.connect('expenses.db')
    c = conn.cursor()
    c.execute("SELECT category, SUM(amount) FROM expenses GROUP BY category")
    category_data = c.fetchall()
    conn.close()
    labels = [row[0] for row in category_data]
    values = [row[1] for row in category_data]
    return jsonify({'labels': labels, 'values': values})    

# --------------Run  App------------
if __name__ == '__main__':
    init_db()
    app.run(debug=True)





     



        