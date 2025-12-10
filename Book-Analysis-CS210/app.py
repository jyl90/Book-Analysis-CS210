#!/usr/bin/env python3

from flask import Flask, render_template, request, jsonify
import sqlite3
import json
import os

app = Flask(__name__)
DB_NAME = 'books.db'

if not os.path.exists(DB_NAME):
    print(f"Database '{DB_NAME}' not found. Creating...")
    from database import init_db
    init_db()
else:
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM books")
    count = cursor.fetchone()[0]
    print(f"Database loaded with {count} books")
    conn.close()

@app.route('/')
def index():
    """Main dashboard"""
    from database import get_database_stats
    stats = get_database_stats()
    
    return render_template('index.html', total_books=stats['total_books'], avg_rating=round(stats['avg_rating'], 2), categories=stats['unique_categories'])

@app.route('/collect', methods=['GET', 'POST'])
def collect():
    """Data collection page"""
    if request.method == 'POST':
        try:
            if request.is_json:
                data = request.get_json()
                categories_str = data.get('categories', '')
                books_per = data.get('books_per', 10)
            else:
                categories_str = request.form.get('categories', '')
                books_per = request.form.get('books_per', 10)
            
            print(f"Request to collect data:")
            print(f"Categories: {categories_str}")
            print(f"Books per: {books_per}")
            
            if not categories_str:
                return jsonify({'status': 'error', 'message': 'No categories provided'})
            
            categories = [cat.strip() for cat in categories_str.split(',') if cat.strip()]
            
            try:
                books_per = int(books_per)
                if books_per > 50:
                    books_per = 50
            except:
                books_per = 10
            
            from data_collection import collect_new_books_by_category
            
            collected = collect_new_books_by_category(categories, books_per)
            
            return jsonify({
                'status': 'success', 'collected': collected, 'categories': categories, 'message': f'Successfully collected {collected} new books!'
            })
            
        except Exception as e:
            print(f"Error in collection: {e}")
            return jsonify({'status': 'error', 'message': str(e)})
    
    return render_template('collection.html')

@app.route('/analysis')
def analysis():
    """Data analysis page"""
    from analysis import get_ratings_by_category, get_publications_by_year
    
    ratings_data = get_ratings_by_category()
    publications_data = get_publications_by_year()
    
    return render_template('analysis.html', ratings=json.dumps(ratings_data), publications=json.dumps(publications_data))

@app.route('/predict', methods=['GET', 'POST'])
def predict():
    """Rating prediction page"""
    if request.method == 'POST':
        try:
            data = request.get_json()
            category = data.get('category')
            year = data.get('year', 2020)
            
            if not category:
                return jsonify({'error': 'Category is required'})
            
            from model import predict_rating, get_prediction_explanation
            
            try:
                year = int(year)
            except:
                year = 2020
            
            predicted_rating = predict_rating(category, year)
            explanation = get_prediction_explanation(category, year, predicted_rating)
            
            return jsonify({
                'prediction': predicted_rating, 'explanation': explanation, 'category': category, 'year': year
            })
            
        except Exception as e:
            return jsonify({'error': str(e)})
    
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT DISTINCT category FROM books WHERE category IS NOT NULL AND category != 'Unknown' ORDER BY category")
    categories = [row[0] for row in cursor.fetchall()]
    conn.close()
    
    return render_template('model.html', categories=categories)

@app.route('/stats')
def stats():
    """Get real-time statistics"""
    from database import get_database_stats
    
    stats = get_database_stats()
    
    return jsonify({
        'total': stats['total_books'],
        'avg_rating': round(stats['avg_rating'], 2),
        'categories': stats['unique_categories']
    })

@app.route('/export/csv')
def export_csv():
    """Export books as CSV"""
    import csv
    from io import StringIO
    from flask import make_response
    
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM books")
    books = cursor.fetchall()
    conn.close()
    
    output = StringIO()
    writer = csv.writer(output)
    writer.writerow(['ID', 'Title', 'Author', 'Rating', 'Year', 'Category'])
    writer.writerows(books)
    
    response = make_response(output.getvalue())
    response.headers['Content-Disposition'] = 'attachment; filename=books_export.csv'
    response.headers['Content-type'] = 'text/csv'
    return response

if __name__ == '__main__':
    app.run(debug=True, port=5001)