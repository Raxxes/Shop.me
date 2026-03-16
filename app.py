from flask import Flask, render_template, request, jsonify, session, redirect, url_for
from config import Config
from models import db, User, Category, Product, Order, OrderItem, Cart, Wishlist

app = Flask(__name__)
app.config.from_object(Config)

db.init_app(app)

# Import blueprints
from auth import auth_bp
from admin import admin_bp

app.register_blueprint(auth_bp, url_prefix='/auth')
app.register_blueprint(admin_bp, url_prefix='/admin')

@app.route('/')
def index():
    categories = Category.query.all()
    products = Product.query.limit(8).all()
    return render_template('index.html', categories=categories, products=products)

@app.route('/product/<int:product_id>')
def product_detail(product_id):
    product = Product.query.get_or_404(product_id)
    return render_template('product_detail.html', product=product)

@app.route('/cart')
def view_cart():
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))
    cart_items = Cart.query.filter_by(user_id=session['user_id']).all()
    
    # Calculate totals
    total_cost = 0
    items_data = []
    for item in cart_items:
        product = Product.query.get(item.product_id)
        if product:
            item_total = product.price * item.quantity
            total_cost += item_total
            items_data.append({
                'cart_id': item.id,
                'product': product,
                'quantity': item.quantity,
                'item_total': item_total
            })
            
    return render_template('cart.html', items=items_data, total_cost=total_cost)

@app.route('/checkout', methods=['GET', 'POST'])
def checkout():
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))
        
    user = User.query.get(session['user_id'])
    cart_items = Cart.query.filter_by(user_id=session['user_id']).all()
    
    if not cart_items:
        return redirect(url_for('view_cart'))
        
    total_cost = 0
    valid_items = []
    for item in cart_items:
        product = Product.query.get(item.product_id)
        if product:
            total_cost += product.price * item.quantity
            valid_items.append((item, product))
        else:
            # Clean up cart item if product was deleted
            db.session.delete(item)
    db.session.commit()
    
    if request.method == 'POST':
        # Dummy Payment Simulation
        address = request.form.get('address')
        payment_method = request.form.get('payment_method', 'COD')
        
        new_order = Order(
            user_id=user.id,
            total_amount=total_cost,
            status='Placed',
            payment_method=payment_method,
            address=address
        )
        db.session.add(new_order)
        db.session.commit()
        
        for item, product in valid_items:
            order_item = OrderItem(
                order_id=new_order.id,
                product_id=product.id,
                quantity=item.quantity,
                price=product.price
            )
            db.session.add(order_item)
            # clear cart
            db.session.delete(item)
            
        db.session.commit()
        
        # In a real app we would send a notification here
        print(f"[NOTIFICATION] Admin: New order {new_order.id} placed by {user.name}")
        print(f"[NOTIFICATION] User {user.email}: Congratulations! Your order has been successfully placed.")
        
        return render_template('checkout_success.html', order_id=new_order.id)
        
    return render_template('checkout.html', total_cost=total_cost, user=user)

@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))
    user = User.query.get(session['user_id'])
    orders = Order.query.filter_by(user_id=user.id).order_by(Order.created_at.desc()).all()
    return render_template('dashboard.html', user=user, orders=orders)


# API endpoints for cart
@app.route('/api/cart/add', methods=['POST'])
def add_to_cart():
    if 'user_id' not in session:
        return jsonify({'success': False, 'message': 'Please login first'}), 401
        
    data = request.json
    product_id = data.get('product_id')
    
    # Check if already in cart
    existing_item = Cart.query.filter_by(user_id=session['user_id'], product_id=product_id).first()
    if existing_item:
        existing_item.quantity += 1
    else:
        new_item = Cart(user_id=session['user_id'], product_id=product_id)
        db.session.add(new_item)
    
    db.session.commit()
    return jsonify({'success': True, 'message': 'Added to cart'})


@app.route('/api/cart/update', methods=['POST'])
def update_cart():
    if 'user_id' not in session:
        return jsonify({'success': False}), 401
    
    data = request.json
    cart_id = data.get('cart_id')
    action = data.get('action') # 'increase', 'decrease', 'remove'
    
    item = Cart.query.get(cart_id)
    if item and item.user_id == session['user_id']:
        if action == 'increase':
            item.quantity += 1
        elif action == 'decrease' and item.quantity > 1:
            item.quantity -= 1
        elif action == 'remove':
            db.session.delete(item)
        
        db.session.commit()
        return jsonify({'success': True})
    return jsonify({'success': False})

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        # Seed dummy admin user if not exists
        if not User.query.filter_by(email='admin@shop.me').first():
            from werkzeug.security import generate_password_hash
            hashed_pw = generate_password_hash('admin123')
            admin = User(name='Admin', email='admin@shop.me', password_hash=hashed_pw, role='admin')
            db.session.add(admin)
            
        # Seed default categories
        default_categories = ['Phone', 'Laptop', 'Electronics']
        for cat_name in default_categories:
            if not Category.query.filter_by(name=cat_name).first():
                new_cat = Category(name=cat_name)
                db.session.add(new_cat)
        
        db.session.commit()
    app.run(debug=True, port=5000)
