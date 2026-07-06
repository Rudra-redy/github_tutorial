import sqlite3
from datetime import datetime

DATABASE_NAME = 'expenses.db'

def get_db_connection():
    conn = sqlite3.connect(DATABASE_NAME)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS expenses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date TEXT NOT NULL,
            amount REAL NOT NULL,
            category TEXT NOT NULL,
            description TEXT
        )
    ''')
    conn.commit()
    conn.close()

def add_expense(date, amount, category, description):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        'INSERT INTO expenses (date, amount, category, description) VALUES (?, ?, ?, ?)',
        (date, amount, category, description)
    )
    conn.commit()
    conn.close()

def get_all_expenses(sort_by='date', order='DESC'):
    conn = get_db_connection()
    
    valid_sorts = {'date', 'amount', 'category'}
    if sort_by not in valid_sorts:
        sort_by = 'date'
    order = 'DESC' if order.upper() == 'DESC' else 'ASC'
    
    query = f'SELECT * FROM expenses ORDER BY {sort_by} {order}'
    expenses = conn.execute(query).fetchall()
    conn.close()
    return [dict(ix) for ix in expenses]

def get_expense(id):
    conn = get_db_connection()
    expense = conn.execute('SELECT * FROM expenses WHERE id = ?', (id,)).fetchone()
    conn.close()
    return dict(expense) if expense else None

def update_expense(id, date, amount, category, description):
    conn = get_db_connection()
    conn.execute(
        'UPDATE expenses SET date = ?, amount = ?, category = ?, description = ? WHERE id = ?',
        (date, amount, category, description, id)
    )
    conn.commit()
    conn.close()

def delete_expense(id):
    conn = get_db_connection()
    conn.execute('DELETE FROM expenses WHERE id = ?', (id,))
    conn.commit()
    conn.close()

def get_monthly_summary(year, month):
    conn = get_db_connection()
    
    month_str = f"{int(month):02d}"
    year_month = f"{year}-{month_str}"
    
    
    total_query = "SELECT SUM(amount) as total FROM expenses WHERE strftime('%Y-%m', date) = ?"
    total_result = conn.execute(total_query, (year_month,)).fetchone()
    total = total_result['total'] if total_result['total'] else 0.0
    
    
    cat_query = """
        SELECT category, SUM(amount) as total 
        FROM expenses 
        WHERE strftime('%Y-%m', date) = ?
        GROUP BY category
        ORDER BY total DESC
    """
    categories = conn.execute(cat_query, (year_month,)).fetchall()
    
    
    
    days_query = "SELECT COUNT(DISTINCT date) as days FROM expenses WHERE strftime('%Y-%m', date) = ?"
    days_result = conn.execute(days_query, (year_month,)).fetchone()
    days = days_result['days'] if days_result['days'] else 1
    avg_daily = total / days if days > 0 and total > 0 else 0.0

    conn.close()
    
    return {
        'total': total,
        'categories': [dict(cat) for cat in categories],
        'average_daily': avg_daily
    }

def generate_insights(summary):
    insights = []
    total = summary['total']
    categories = summary['categories']
    
    if total == 0:
        return ["No expenses recorded for this month. Great job saving or start tracking your expenses!"]
    
    if categories:
        highest = categories[0]
        insights.append(f"Your highest spending category is '{highest['category']}' at ${highest['total']:.2f}.")
        
        if highest['category'] in ['Entertainment', 'Shopping'] and highest['total'] > (total * 0.3):
            insights.append("Consider reducing 'Entertainment' or 'Shopping' expenses to increase savings.")
        
        if highest['category'] == 'Food' and highest['total'] > (total * 0.4):
            insights.append("Food takes up a significant portion of your budget. Consider meal planning or cooking at home more often to save money.")
            
    insights.append(f"Your average daily spending on days with recorded expenses is ${summary['average_daily']:.2f}.")
    
    return insights
