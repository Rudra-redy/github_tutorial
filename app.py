from flask import Flask, render_template, request, jsonify
from datetime import datetime

app = Flask(__name__)


CATEGORIES = ['Food', 'Travel', 'Bills', 'Shopping', 'Entertainment', 'Others']


expenses_db = [
    {"id": 1, "date": "2026-04-01", "amount": 45.50, "category": "Food", "description": "Lunch with team"},
    {"id": 2, "date": "2026-04-02", "amount": 120.00, "category": "Travel", "description": "Uber to Airport"},
    {"id": 3, "date": "2026-04-05", "amount": 80.00, "category": "Bills", "description": "Internet Bill"},
    {"id": 4, "date": "2026-04-10", "amount": 150.00, "category": "Shopping", "description": "New sneakers"},
    {"id": 5, "date": "2026-04-12", "amount": 60.00, "category": "Entertainment", "description": "Movie tickets"},
    {"id": 6, "date": "2026-04-15", "amount": 30.00, "category": "Food", "description": "Groceries"},
    {"id": 7, "date": "2026-04-20", "amount": 200.00, "category": "Others", "description": "Gym membership"},
]
current_id = 8



@app.route('/')
@app.route('/dashboard')
@app.route('/home')
@app.route('/index')
def index():
    return render_template('dashboard.html', categories=CATEGORIES)

@app.route('/expenses')
def view_expenses():
    return render_template('expenses.html', categories=CATEGORIES)

@app.route('/report')
def view_report():
    return render_template('report.html')




@app.route('/api/expenses', methods=['GET'])
def api_get_expenses():
    sort_by = request.args.get('sort', 'date')
    order = request.args.get('order', 'DESC')
    
    
    sorted_expenses = sorted(expenses_db, key=lambda x: x.get(sort_by, ''), reverse=(order == 'DESC'))
    return jsonify(sorted_expenses)

@app.route('/api/expenses', methods=['POST'])
def api_add_expense():
    global current_id
    data = request.json
    
    date = data.get('date')
    amount = data.get('amount')
    category = data.get('category')
    description = data.get('description', '')

    
    if not date or not amount or not category:
        return jsonify({'error': 'Date, amount, and category are required.'}), 400
    try:
        amount = float(amount)
        if amount <= 0: return jsonify({'error': 'Amount must be positive.'}), 400
    except ValueError: 
        return jsonify({'error': 'Amount must be a valid number.'}), 400

    if category not in CATEGORIES: return jsonify({'error': 'Invalid category.'}), 400
        
    try: datetime.strptime(date, '%Y-%m-%d')
    except ValueError: return jsonify({'error': 'Invalid date format. Use YYYY-MM-DD.'}), 400

    new_exp = {
        'id': current_id,
        'date': date,
        'amount': amount,
        'category': category,
        'description': description
    }
    expenses_db.append(new_exp)
    current_id += 1
    return jsonify({'success': True, 'message': 'Expense added successfully.'}), 201

@app.route('/api/expenses/<int:id>', methods=['PUT'])
def api_update_expense(id):
    data = request.json
    expense = next((e for e in expenses_db if e['id'] == id), None)
    if not expense:
        return jsonify({'error': 'Expense not found.'}), 404
        
    date = data.get('date')
    amount = data.get('amount')
    category = data.get('category')
    description = data.get('description', '')

    
    try: amount = float(amount)
    except: return jsonify({'error': 'Amount must be valid.'}), 400

    expense.update({
        'date': date,
        'amount': amount,
        'category': category,
        'description': description
    })
    return jsonify({'success': True, 'message': 'Expense updated successfully.'})

@app.route('/api/expenses/<int:id>', methods=['DELETE'])
def api_delete_expense(id):
    global expenses_db
    expenses_db = [e for e in expenses_db if e['id'] != id]
    return jsonify({'success': True, 'message': 'Expense deleted successfully.'})

@app.route('/api/report', methods=['GET'])
def api_get_report():
    year = request.args.get('year', datetime.now().year, type=int)
    month = request.args.get('month', datetime.now().month, type=int)
    
    month_str = f"{year}-{int(month):02d}"
    monthly_expenses = [e for e in expenses_db if e['date'].startswith(month_str)]
    
    total = sum(e['amount'] for e in monthly_expenses)
    
    cat_totals = {}
    for e in monthly_expenses:
        cat_totals[e['category']] = cat_totals.get(e['category'], 0) + e['amount']
    
    categories = [{'category': k, 'total': v} for k, v in sorted(cat_totals.items(), key=lambda x: x[1], reverse=True)]
    
    unique_days = len(set(e['date'] for e in monthly_expenses))
    avg_daily = total / unique_days if unique_days > 0 else 0.0
    
    summary = {
        'total': total,
        'categories': categories,
        'average_daily': avg_daily
    }
    
    insights = []
    if total == 0:
        insights.append("No expenses recorded for this month. Great job saving or start tracking your expenses!")
    else:
        if categories:
            highest = categories[0]
            insights.append(f"Your highest spending category is '{highest['category']}' at ${highest['total']:.2f}.")
            if highest['category'] in ['Entertainment', 'Shopping'] and highest['total'] > (total * 0.3):
                insights.append("Consider reducing 'Entertainment' or 'Shopping' expenses to increase savings.")
            if highest['category'] == 'Food' and highest['total'] > (total * 0.4):
                insights.append("Food takes up a significant portion of your budget. Consider meal planning or cooking at home more often to save money.")
        insights.append(f"Your average daily spending on days with recorded expenses is ${avg_daily:.2f}.")
    
    return jsonify({
        'year': year,
        'month': month,
        'summary': summary,
        'insights': insights
    })

if __name__ == '__main__':
    app.run(debug=True, port=5000)
