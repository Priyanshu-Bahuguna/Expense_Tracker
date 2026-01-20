from app.db import get_db_connection
from app.models import Transaction
from datetime import datetime
from collections import defaultdict

def add_transaction(transaction):
    """Add a new transaction to the database"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute('''
        INSERT INTO transactions (amount, type, category, date, note)
        VALUES (?, ?, ?, ?, ?)
    ''', (transaction.amount, transaction.type, transaction.category, 
          transaction.date, transaction.note))
    
    transaction_id = cursor.lastrowid
    conn.commit()
    conn.close()
    
    return transaction_id

def get_all_transactions():
    """Retrieve all transactions"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute('SELECT * FROM transactions ORDER BY date DESC, created_at DESC')
    rows = cursor.fetchall()
    conn.close()
    
    return [Transaction.from_db_row(row) for row in rows]

def get_transaction_by_id(transaction_id):
    """Get a specific transaction by ID"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute('SELECT * FROM transactions WHERE id = ?', (transaction_id,))
    row = cursor.fetchone()
    conn.close()
    
    return Transaction.from_db_row(row) if row else None

def delete_transaction(transaction_id):
    """Delete a transaction"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute('DELETE FROM transactions WHERE id = ?', (transaction_id,))
    deleted = cursor.rowcount > 0
    conn.commit()
    conn.close()
    
    return deleted

def monthly_summary(year=None, month=None):
    """Calculate monthly income, expenses, and balance"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    if year and month:
        # Specific month
        date_filter = f"{year}-{month:02d}%"
        cursor.execute('''
            SELECT type, SUM(amount) as total
            FROM transactions
            WHERE date LIKE ?
            GROUP BY type
        ''', (date_filter,))
    else:
        # All time
        cursor.execute('''
            SELECT type, SUM(amount) as total
            FROM transactions
            GROUP BY type
        ''')
    
    rows = cursor.fetchall()
    conn.close()
    
    summary = {'income': 0, 'expense': 0, 'balance': 0}
    
    for row in rows:
        summary[row['type']] = row['total']
    
    summary['balance'] = summary['income'] - summary['expense']
    
    return summary

def category_breakdown(transaction_type=None):
    """Get spending breakdown by category"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    if transaction_type:
        cursor.execute('''
            SELECT category, SUM(amount) as total, COUNT(*) as count
            FROM transactions
            WHERE type = ?
            GROUP BY category
            ORDER BY total DESC
        ''', (transaction_type,))
    else:
        cursor.execute('''
            SELECT category, type, SUM(amount) as total, COUNT(*) as count
            FROM transactions
            GROUP BY category, type
            ORDER BY total DESC
        ''')
    
    rows = cursor.fetchall()
    conn.close()
    
    breakdown = []
    for row in rows:
        breakdown.append({
            'category': row['category'],
            'type': row.get('type'),
            'total': row['total'],
            'count': row['count']
        })
    
    return breakdown

def search_transactions(category=None, transaction_type=None, 
                       start_date=None, end_date=None, min_amount=None, max_amount=None):
    """Search and filter transactions"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    query = 'SELECT * FROM transactions WHERE 1=1'
    params = []
    
    if category:
        query += ' AND category = ?'
        params.append(category)
    
    if transaction_type:
        query += ' AND type = ?'
        params.append(transaction_type)
    
    if start_date:
        query += ' AND date >= ?'
        params.append(start_date)
    
    if end_date:
        query += ' AND date <= ?'
        params.append(end_date)
    
    if min_amount:
        query += ' AND amount >= ?'
        params.append(min_amount)
    
    if max_amount:
        query += ' AND amount <= ?'
        params.append(max_amount)
    
    query += ' ORDER BY date DESC, created_at DESC'
    
    cursor.execute(query, params)
    rows = cursor.fetchall()
    conn.close()
    
    return [Transaction.from_db_row(row) for row in rows]

def get_monthly_trends(months=6):
    """Get income and expense trends for the last N months"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT 
            strftime('%Y-%m', date) as month,
            type,
            SUM(amount) as total
        FROM transactions
        GROUP BY month, type
        ORDER BY month DESC
        LIMIT ?
    ''', (months * 2,))  # *2 because we have income and expense
    
    rows = cursor.fetchall()
    conn.close()
    
    trends = defaultdict(lambda: {'income': 0, 'expense': 0})
    
    for row in rows:
        trends[row['month']][row['type']] = row['total']
    
    result = []
    for month, data in sorted(trends.items(), reverse=True):
        result.append({
            'month': month,
            'income': data['income'],
            'expense': data['expense'],
            'balance': data['income'] - data['expense']
        })
    
    return result