#!/usr/bin/env python3

import sqlite3

DB_NAME = 'books.db'

def predict_rating(category, year=2020):
    """Predict rating for a book"""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT AVG(rating), COUNT(*)
        FROM books 
        WHERE category = ? AND rating > 0
    ''', (category,))
    
    avg_rating, count = cursor.fetchone()
    
    if not avg_rating or count < 2:
        cursor.execute("SELECT AVG(rating) FROM books WHERE rating > 0")
        avg_rating = cursor.fetchone()[0] or 3.5
        count = 0
    
    conn.close()
    
    prediction = float(avg_rating)
    
    if count < 5:
        prediction = (prediction * 0.7) + (3.5 * 0.3)
    
    if year > 2015:
        prediction += 0.05
    elif year < 1990:
        prediction -= 0.05
    
    prediction = max(1.0, min(5.0, prediction))
    
    return round(prediction, 2)

def get_prediction_explanation(category, year, predicted_rating):
    """Generate explanation for prediction"""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT COUNT(*), AVG(rating), MIN(rating), MAX(rating)
        FROM books 
        WHERE category = ? AND rating > 0
    ''', (category,))
    
    count, avg, min_r, max_r = cursor.fetchone()
    
    explanations = []
    
    if count and count > 0:
        explanations.append(f"Based on {count} books in '{category}' category")
        explanations.append(f"Average rating in this category: {avg:.2f}")
        explanations.append(f"Rating range: {min_r:.1f} to {max_r:.1f}")
        
        if predicted_rating > avg:
            explanations.append("Predicted slightly higher than category average")
        elif predicted_rating < avg:
            explanations.append("Predicted slightly lower than category average")
    else:
        explanations.append(f"No specific data found for '{category}'")
        explanations.append("Using overall average from all books")
    
    if count >= 10:
        confidence = "High"
    elif count >= 5:
        confidence = "Medium"
    else:
        confidence = "Low"
    
    explanations.append(f"Confidence: {confidence}")
    
    conn.close()
    return explanations