from datetime import datetime

class Transaction:
    """Transaction model representing income or expense"""
    
    def __init__(self, amount, type, category, date, note=None, id=None, created_at=None):
        self.id = id
        self.amount = float(amount)
        self.type = type.lower()
        self.category = category
        self.date = date
        self.note = note
        self.created_at = created_at
        
        # Validation
        if self.type not in ['income', 'expense']:
            raise ValueError("Type must be 'income' or 'expense'")
        
        if self.amount <= 0:
            raise ValueError("Amount must be positive")
    
    def to_dict(self):
        """Convert transaction to dictionary"""
        return {
            'id': self.id,
            'amount': self.amount,
            'type': self.type,
            'category': self.category,
            'date': self.date,
            'note': self.note,
            'created_at': self.created_at
        }
    
    @staticmethod
    def from_dict(data):
        """Create transaction from dictionary"""
        return Transaction(
            amount=data.get('amount'),
            type=data.get('type'),
            category=data.get('category'),
            date=data.get('date'),
            note=data.get('note')
        )
    
    @staticmethod
    def from_db_row(row):
        """Create transaction from database row"""
        return Transaction(
            id=row['id'],
            amount=row['amount'],
            type=row['type'],
            category=row['category'],
            date=row['date'],
            note=row['note'],
            created_at=row['created_at']
        )