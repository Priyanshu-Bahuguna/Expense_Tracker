import pytest
import json
import os
import sys

# Add parent directory to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app.routes import flask_app
from app.db import get_db_connection

@pytest.fixture
def client():
    """Create a test client"""
    flask_app.config['TESTING'] = True
    with flask_app.test_client() as client:
        yield client
    
    # Clean up database after tests
    conn = get_db_connection()
    conn.execute('DELETE FROM transactions')
    conn.commit()
    conn.close()

def test_home(client):
    """Test home endpoint"""
    response = client.get('/')
    assert response.status_code == 200
    data = json.loads(response.data)
    assert 'message' in data
    assert 'Smart Expense Tracker' in data['message']

def test_add_transaction_success(client):
    """Test adding a valid transaction"""
    transaction_data = {
        'amount': 500.0,
        'type': 'expense',
        'category': 'Food',
        'date': '2025-01-15',
        'note': 'Grocery shopping'
    }
    
    response = client.post('/add',
                          data=json.dumps(transaction_data),
                          content_type='application/json')
    
    assert response.status_code == 201
    data = json.loads(response.data)
    assert 'id' in data
    assert data['message'] == 'Transaction added successfully'

def test_add_transaction_missing_field(client):
    """Test adding transaction with missing field"""
    transaction_data = {
        'amount': 500.0,
        'type': 'expense',
        'category': 'Food'
        # Missing 'date'
    }
    
    response = client.post('/add',
                          data=json.dumps(transaction_data),
                          content_type='application/json')
    
    assert response.status_code == 400
    data = json.loads(response.data)
    assert 'error' in data

def test_add_transaction_invalid_type(client):
    """Test adding transaction with invalid type"""
    transaction_data = {
        'amount': 500.0,
        'type': 'invalid',
        'category': 'Food',
        'date': '2025-01-15'
    }
    
    response = client.post('/add',
                          data=json.dumps(transaction_data),
                          content_type='application/json')
    
    assert response.status_code == 400

def test_get_all_transactions(client):
    """Test getting all transactions"""
    # Add a transaction first
    transaction_data = {
        'amount': 1000.0,
        'type': 'income',
        'category': 'Salary',
        'date': '2025-01-01'
    }
    client.post('/add', data=json.dumps(transaction_data), content_type='application/json')
    
    response = client.get('/transactions')
    assert response.status_code == 200
    data = json.loads(response.data)
    assert 'transactions' in data
    assert data['count'] >= 1

def test_get_transaction_by_id(client):
    """Test getting a specific transaction"""
    # Add a transaction
    transaction_data = {
        'amount': 200.0,
        'type': 'expense',
        'category': 'Transport',
        'date': '2025-01-10'
    }
    
    add_response = client.post('/add', 
                               data=json.dumps(transaction_data),
                               content_type='application/json')
    transaction_id = json.loads(add_response.data)['id']
    
    # Get the transaction
    response = client.get(f'/transactions/{transaction_id}')
    assert response.status_code == 200
    data = json.loads(response.data)
    assert data['amount'] == 200.0
    assert data['category'] == 'Transport'

def test_get_nonexistent_transaction(client):
    """Test getting a transaction that doesn't exist"""
    response = client.get('/transactions/99999')
    assert response.status_code == 404

def test_delete_transaction(client):
    """Test deleting a transaction"""
    # Add a transaction
    transaction_data = {
        'amount': 150.0,
        'type': 'expense',
        'category': 'Entertainment',
        'date': '2025-01-12'
    }
    
    add_response = client.post('/add',
                               data=json.dumps(transaction_data),
                               content_type='application/json')
    transaction_id = json.loads(add_response.data)['id']
    
    # Delete it
    response = client.delete(f'/transactions/{transaction_id}')
    assert response.status_code == 200
    
    # Verify it's gone
    get_response = client.get(f'/transactions/{transaction_id}')
    assert get_response.status_code == 404

def test_monthly_summary(client):
    """Test monthly summary analytics"""
    # Add some transactions
    transactions = [
        {'amount': 5000, 'type': 'income', 'category': 'Salary', 'date': '2025-01-01'},
        {'amount': 1000, 'type': 'expense', 'category': 'Rent', 'date': '2025-01-05'},
        {'amount': 500, 'type': 'expense', 'category': 'Food', 'date': '2025-01-10'}
    ]
    
    for t in transactions:
        client.post('/add', data=json.dumps(t), content_type='application/json')
    
    response = client.get('/analytics/monthly')
    assert response.status_code == 200
    data = json.loads(response.data)
    assert 'summary' in data
    assert data['summary']['income'] >= 5000
    assert data['summary']['expense'] >= 1500

def test_category_breakdown(client):
    """Test category breakdown analytics"""
    transactions = [
        {'amount': 500, 'type': 'expense', 'category': 'Food', 'date': '2025-01-01'},
        {'amount': 300, 'type': 'expense', 'category': 'Food', 'date': '2025-01-05'},
        {'amount': 1000, 'type': 'expense', 'category': 'Rent', 'date': '2025-01-01'}
    ]
    
    for t in transactions:
        client.post('/add', data=json.dumps(t), content_type='application/json')
    
    response = client.get('/analytics/category?type=expense')
    assert response.status_code == 200
    data = json.loads(response.data)
    assert 'breakdown' in data
    assert len(data['breakdown']) >= 2

def test_filter_by_category(client):
    """Test filtering transactions by category"""
    transactions = [
        {'amount': 500, 'type': 'expense', 'category': 'Food', 'date': '2025-01-01'},
        {'amount': 300, 'type': 'expense', 'category': 'Transport', 'date': '2025-01-05'}
    ]
    
    for t in transactions:
        client.post('/add', data=json.dumps(t), content_type='application/json')
    
    response = client.get('/filter?category=Food')
    assert response.status_code == 200
    data = json.loads(response.data)
    assert all(t['category'] == 'Food' for t in data['transactions'])

def test_filter_by_date_range(client):
    """Test filtering by date range"""
    transactions = [
        {'amount': 500, 'type': 'expense', 'category': 'Food', 'date': '2025-01-01'},
        {'amount': 300, 'type': 'expense', 'category': 'Food', 'date': '2025-01-15'}
    ]
    
    for t in transactions:
        client.post('/add', data=json.dumps(t), content_type='application/json')
    
    response = client.get('/filter?start_date=2025-01-01&end_date=2025-01-10')
    assert response.status_code == 200
    data = json.loads(response.data)
    assert len(data['transactions']) >= 1

def test_filter_by_amount_range(client):
    """Test filtering by amount range"""
    transactions = [
        {'amount': 100, 'type': 'expense', 'category': 'Food', 'date': '2025-01-01'},
        {'amount': 500, 'type': 'expense', 'category': 'Food', 'date': '2025-01-05'},
        {'amount': 1000, 'type': 'expense', 'category': 'Rent', 'date': '2025-01-01'}
    ]
    
    for t in transactions:
        client.post('/add', data=json.dumps(t), content_type='application/json')
    
    response = client.get('/filter?min_amount=200&max_amount=800')
    assert response.status_code == 200
    data = json.loads(response.data)
    for t in data['transactions']:
        assert 200 <= t['amount'] <= 800