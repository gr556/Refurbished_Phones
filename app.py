from flask import Flask, render_template, request, redirect, url_for, flash
import pandas as pd
import os
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.secret_key = 'your_secret_key_here'
app.config['UPLOAD_FOLDER'] = 'uploads'

class Phone:
    def __init__(self, id, model, brand, condition, storage, color, stock, cost_price):
        self.id = id
        self.model = model
        self.brand = brand
        self.condition = condition
        self.storage = storage
        self.color = color
        self.stock = stock
        self.cost_price = cost_price
        self.platform_prices = {}
        self.calculate_platform_prices()
        
    def calculate_platform_prices(self):
        # Platform X: 10% fee
        self.platform_prices['X'] = round(self.cost_price * 1.1, 2)
        
        # Platform Y: 8% fee + $2
        self.platform_prices['Y'] = round(self.cost_price * 1.08 + 2, 2)
        
        # Platform Z: 12% fee
        self.platform_prices['Z'] = round(self.cost_price * 1.12, 2)
        
    def map_condition_to_platform(self, platform):
        condition_mapping = {
            'X': {'New': 'New', 'Good': 'Good', 'Scrap': 'Scrap'},
            'Y': {'New': '3 stars (Excellent)', 'Good': '2 stars (Good)', 'Scrap': '1 star (Usable)'},
            'Z': {'New': 'New', 'Good': 'As New', 'Scrap': 'Good'}
        }
        return condition_mapping[platform][self.condition]

class InventoryManager:
    def __init__(self, data_file='data/inventory.csv'):
        self.data_file = data_file
        self.phones = []
        self.load_inventory()
        
    def load_inventory(self):
        if os.path.exists(self.data_file):
            df = pd.read_csv(self.data_file)
            for _, row in df.iterrows():
                phone = Phone(
                    row['id'], row['model'], row['brand'], 
                    row['condition'], row['storage'], row['color'],
                    row['stock'], row['cost_price']
                )
                self.phones.append(phone)
        else:
            df = pd.DataFrame(columns=[
                'id', 'model', 'brand', 'condition', 'storage', 
                'color', 'stock', 'cost_price'
            ])
            df.to_csv(self.data_file, index=False)
    
    def add_phone(self, phone_data):
        new_id = max([p.id for p in self.phones], default=0) + 1
        phone = Phone(
            new_id, phone_data['model'], phone_data['brand'],
            phone_data['condition'], phone_data['storage'], 
            phone_data['color'], phone_data['stock'], 
            phone_data['cost_price']
        )
        self.phones.append(phone)
        self.save_inventory()
        return phone
    
    def update_phone(self, phone_id, update_data):
        for phone in self.phones:
            if phone.id == phone_id:
                for key, value in update_data.items():
                    if hasattr(phone, key):
                        setattr(phone, key, value)
                phone.calculate_platform_prices()
                self.save_inventory()
                return phone
        return None
    
    def delete_phone(self, phone_id):
        self.phones = [p for p in self.phones if p.id != phone_id]
        self.save_inventory()
    
    def save_inventory(self):
        data = []
        for phone in self.phones:
            data.append({
                'id': phone.id,
                'model': phone.model,
                'brand': phone.brand,
                'condition': phone.condition,
                'storage': phone.storage,
                'color': phone.color,
                'stock': phone.stock,
                'cost_price': phone.cost_price
            })
        df = pd.DataFrame(data)
        df.to_csv(self.data_file, index=False)
    
    def bulk_upload(self, file_path):
        try:
            df = pd.read_csv(file_path)
            for _, row in df.iterrows():
                self.add_phone({
                    'model': row['model'],
                    'brand': row['brand'],
                    'condition': row['condition'],
                    'storage': row['storage'],
                    'color': row['color'],
                    'stock': row['stock'],
                    'cost_price': row['cost_price']
                })
            return True, "Bulk upload successful"
        except Exception as e:
            return False, f"Error during bulk upload: {str(e)}"

inventory_manager = InventoryManager()

def validate_phone_data(data):
    errors = []
    
    required_fields = ['model', 'brand', 'condition', 'storage', 'color']
    for field in required_fields:
        if not data.get(field) or not data[field].strip():
            errors.append(f"{field} is required")
    
    try:
        stock = int(data.get('stock', 0))
        if stock < 0:
            errors.append("Stock must be a positive number")
    except ValueError:
        errors.append("Stock must be a valid number")
    
    try:
        cost_price = float(data.get('cost_price', 0))
        if cost_price <= 0:
            errors.append("Cost price must be greater than 0")
    except ValueError:
        errors.append("Cost price must be a valid number")
    
    valid_conditions = ['New', 'Good', 'Scrap']
    if data.get('condition') not in valid_conditions:
        errors.append("Condition must be one of: " + ", ".join(valid_conditions))
    
    return errors

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in {'csv'}

@app.route('/')
def index():
    search_query = request.args.get('search', '')
    condition_filter = request.args.get('condition', '')
    
    filtered_phones = inventory_manager.phones
    
    if search_query:
        filtered_phones = [p for p in filtered_phones 
                          if search_query.lower() in p.model.lower() 
                          or search_query.lower() in p.brand.lower()]
    
    if condition_filter:
        filtered_phones = [p for p in filtered_phones if p.condition == condition_filter]
    
    return render_template('index.html', 
                         phones=filtered_phones,
                         search_query=search_query,
                         condition_filter=condition_filter)

@app.route('/add_phone', methods=['GET', 'POST'])
def add_phone():
    if request.method == 'POST':
        phone_data = {
            'model': request.form['model'].strip(),
            'brand': request.form['brand'].strip(),
            'condition': request.form['condition'],
            'storage': request.form['storage'].strip(),
            'color': request.form['color'].strip(),
            'stock': request.form['stock'],
            'cost_price': request.form['cost_price']
        }
        
        errors = validate_phone_data(phone_data)
        if errors:
            for error in errors:
                flash(error, 'error')
            return render_template('add_phone.html', form_data=phone_data)
        
        try:
            phone_data['stock'] = int(phone_data['stock'])
            phone_data['cost_price'] = float(phone_data['cost_price'])
            
            inventory_manager.add_phone(phone_data)
            flash('Phone added successfully!', 'success')
            return redirect(url_for('index'))
        except Exception as e:
            flash(f'Error adding phone: {str(e)}', 'error')
    
    return render_template('add_phone.html')

@app.route('/edit_phone/<int:phone_id>', methods=['GET', 'POST'])
def edit_phone(phone_id):
    phone = next((p for p in inventory_manager.phones if p.id == phone_id), None)
    
    if not phone:
        flash('Phone not found!', 'error')
        return redirect(url_for('index'))
    
    if request.method == 'POST':
        update_data = {
            'model': request.form['model'].strip(),
            'brand': request.form['brand'].strip(),
            'condition': request.form['condition'],
            'storage': request.form['storage'].strip(),
            'color': request.form['color'].strip(),
            'stock': request.form['stock'],
            'cost_price': request.form['cost_price']
        }
        
        errors = validate_phone_data(update_data)
        if errors:
            for error in errors:
                flash(error, 'error')
            return render_template('edit_phone.html', phone=phone)
        
        try:
            update_data['stock'] = int(update_data['stock'])
            update_data['cost_price'] = float(update_data['cost_price'])
            
            inventory_manager.update_phone(phone_id, update_data)
            flash('Phone updated successfully!', 'success')
            return redirect(url_for('index'))
        except Exception as e:
            flash(f'Error updating phone: {str(e)}', 'error')
    
    return render_template('edit_phone.html', phone=phone)

@app.route('/delete_phone/<int:phone_id>')
def delete_phone(phone_id):
    inventory_manager.delete_phone(phone_id)
    flash('Phone deleted successfully!', 'success')
    return redirect(url_for('index'))

@app.route('/bulk_upload', methods=['GET', 'POST'])
def bulk_upload():
    if request.method == 'POST':
        if 'file' not in request.files:
            flash('No file part', 'error')
            return redirect(request.url)
        
        file = request.files['file']
        if file.filename == '':
            flash('No selected file', 'error')
            return redirect(request.url)
        
        if file and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
            file.save(filepath)
            
            success, message = inventory_manager.bulk_upload(filepath)
            if success:
                flash(message, 'success')
            else:
                flash(message, 'error')
            
            return redirect(url_for('index'))
    
    return render_template('bulk_upload.html')

@app.route('/list_phone/<int:phone_id>/<platform>')
def list_phone(phone_id, platform):
    phone = next((p for p in inventory_manager.phones if p.id == phone_id), None)
    
    if not phone:
        flash('Phone not found!', 'error')
        return redirect(url_for('index'))
    
    if phone.stock <= 0:
        flash('Cannot list out-of-stock phone!', 'error')
        return redirect(url_for('index'))
    
    if platform == 'X' and phone.platform_prices['X'] < phone.cost_price * 1.05:
        flash(f'Not profitable to list on {platform} due to high fees!', 'error')
        return redirect(url_for('index'))
    
    platform_condition = phone.map_condition_to_platform(platform)
    
    flash(f'Successfully listed {phone.brand} {phone.model} on Platform {platform} '
          f'for ${phone.platform_prices[platform]} '
          f'(Condition: {platform_condition})', 'success')
    
    return redirect(url_for('index'))

if __name__ == '__main__':
    os.makedirs('data', exist_ok=True)
    os.makedirs('uploads', exist_ok=True)
    app.run(debug=True)