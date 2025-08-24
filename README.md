# Refurbished Phone Selling Application

A Flask web application for managing and selling refurbished phones across multiple e-commerce platforms.

## Features

- Phone inventory management (add, update, delete)
- Stock management with out-of-stock prevention
- Bulk upload via CSV files
- Platform-specific pricing calculations
- Condition mapping for different platforms
- Search and filter functionality
- Input validation and error handling

## Installation

1. Extract the ZIP file to your desired location
2. Navigate to the project directory: `cd refurbished_phones`
3. Install required packages: `pip install -r requirements.txt`

## Running the Application

1. Run the Flask application: `python app.py`
2. Open your web browser and go to: `http://localhost:5000`

## Usage

1. **View Inventory**: The home page shows all phones in inventory
2. **Add Phone**: Use the "Add New Phone" button to add a single phone
3. **Bulk Upload**: Use the "Bulk Upload" option to upload multiple phones via CSV
4. **Edit/Delete**: Use the action buttons next to each phone to edit or delete
5. **List on Platforms**: Use the X, Y, Z buttons to simulate listing on different platforms

## Platform Fee Structures

- Platform X: 10% fee
- Platform Y: 8% fee + $2
- Platform Z: 12% fee

## Condition Mapping

- Platform X: New, Good, Scrap
- Platform Y: 3 stars (Excellent), 2 stars (Good), 1 star (Usable)
- Platform Z: New, As New, Good