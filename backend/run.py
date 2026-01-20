from app.routes import flask_app

if __name__ == '__main__':
    print("Starting Smart Expense Tracker API...")
    print("Server running at http://127.0.0.1:5000")
    flask_app.run(debug=True, host='0.0.0.0', port=5000)