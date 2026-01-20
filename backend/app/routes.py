from flask import request, jsonify, current_app as app
from app import create_app
from app.models import Transaction
from app.services import (
    add_transaction, get_all_transactions, get_transaction_by_id,
    delete_transaction, monthly_summary, category_breakdown,
    search_transactions, get_monthly_trends
)

flask_app = create_app()

@flask_app.route('/', methods=['GET'])
def home():
    """Welcome endpoint"""
    return jsonify({
        'message': 'Smart Expense Tracker API',
        'version': '1.0',
        'endpoints': {
            'POST /add': 'Add a new transaction',
            'GET /transactions': 'Get all transactions',
            'GET /transactions/<id>': 'Get transaction by ID',
            'DELETE /transactions/<id>': 'Delete a transaction',
            'GET /analytics/monthly': 'Get monthly summary',
            'GET /analytics/category': 'Get category breakdown',
            'GET /analytics/trends': 'Get monthly trends',
            'GET /filter': 'Filter transactions'
        }
    })

@flask_app.route('/add', methods=['POST'])
def add():
    """Add a new transaction"""
    try:
        data = request.get_json()
        
        # Validate required fields
        required_fields = ['amount', 'type', 'category', 'date']
        for field in required_fields:
            if field not in data:
                return jsonify({'error': f'Missing required field: {field}'}), 400
        
        # Create transaction
        transaction = Transaction.from_dict(data)
        transaction_id = add_transaction(transaction)
        
        return jsonify({
            'message': 'Transaction added successfully',
            'id': transaction_id
        }), 201
        
    except ValueError as e:
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        return jsonify({'error': f'Internal error: {str(e)}'}), 500

@flask_app.route('/transactions', methods=['GET'])
def get_transactions():
    """Get all transactions"""
    try:
        transactions = get_all_transactions()
        return jsonify({
            'count': len(transactions),
            'transactions': [t.to_dict() for t in transactions]
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@flask_app.route('/transactions/<int:transaction_id>', methods=['GET'])
def get_transaction(transaction_id):
    """Get a specific transaction"""
    try:
        transaction = get_transaction_by_id(transaction_id)
        if transaction:
            return jsonify(transaction.to_dict()), 200
        return jsonify({'error': 'Transaction not found'}), 404
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@flask_app.route('/transactions/<int:transaction_id>', methods=['DELETE'])
def delete_trans(transaction_id):
    """Delete a transaction"""
    try:
        deleted = delete_transaction(transaction_id)
        if deleted:
            return jsonify({'message': 'Transaction deleted successfully'}), 200
        return jsonify({'error': 'Transaction not found'}), 404
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@flask_app.route('/analytics/monthly', methods=['GET'])
def get_monthly_summary():
    """Get monthly summary of income and expenses"""
    try:
        year = request.args.get('year', type=int)
        month = request.args.get('month', type=int)
        
        summary = monthly_summary(year, month)
        
        return jsonify({
            'summary': summary,
            'period': f'{year}-{month:02d}' if year and month else 'all_time'
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@flask_app.route('/analytics/category', methods=['GET'])
def get_category_breakdown():
    """Get category-wise breakdown"""
    try:
        transaction_type = request.args.get('type')
        
        if transaction_type and transaction_type not in ['income', 'expense']:
            return jsonify({'error': 'Type must be income or expense'}), 400
        
        breakdown = category_breakdown(transaction_type)
        
        return jsonify({
            'breakdown': breakdown,
            'type_filter': transaction_type or 'all'
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@flask_app.route('/analytics/trends', methods=['GET'])
def get_trends():
    """Get monthly trends"""
    try:
        months = request.args.get('months', default=6, type=int)
        trends = get_monthly_trends(months)
        
        return jsonify({
            'trends': trends,
            'months_requested': months
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@flask_app.route('/filter', methods=['GET'])
def filter_transactions():
    """Filter transactions based on criteria"""
    try:
        category = request.args.get('category')
        transaction_type = request.args.get('type')
        start_date = request.args.get('start_date')
        end_date = request.args.get('end_date')
        min_amount = request.args.get('min_amount', type=float)
        max_amount = request.args.get('max_amount', type=float)
        
        if transaction_type and transaction_type not in ['income', 'expense']:
            return jsonify({'error': 'Type must be income or expense'}), 400
        
        transactions = search_transactions(
            category=category,
            transaction_type=transaction_type,
            start_date=start_date,
            end_date=end_date,
            min_amount=min_amount,
            max_amount=max_amount
        )
        
        return jsonify({
            'count': len(transactions),
            'filters': {
                'category': category,
                'type': transaction_type,
                'start_date': start_date,
                'end_date': end_date,
                'min_amount': min_amount,
                'max_amount': max_amount
            },
            'transactions': [t.to_dict() for t in transactions]
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500