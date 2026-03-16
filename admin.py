from flask import Blueprint, render_template, request, jsonify, session, redirect, url_for
from models import db, User, Category, Product, Order

admin_bp = Blueprint('admin', __name__)

def is_admin():
    if 'user_id' not in session or session.get('user_role') != 'admin':
        return False
    return True

@admin_bp.before_request
def admin_middleware():
    if not is_admin() and request.endpoint and 'admin.' in request.endpoint:
        return redirect(url_for('index'))

@admin_bp.route('/')
def dashboard():
    total_users = User.query.count()
    total_orders = Order.query.count()
    total_products = Product.query.count()
    total_sales = db.session.query(db.func.sum(Order.total_amount)).scalar() or 0
    
    recent_orders = Order.query.order_by(Order.created_at.desc()).limit(5).all()
    
    return render_template('admin/dashboard.html', 
                            total_users=total_users, 
                            total_orders=total_orders,
                            total_products=total_products,
                            total_sales=total_sales,
                            recent_orders=recent_orders)

@admin_bp.route('/products', methods=['GET'])
def products_list():
    products = Product.query.all()
    categories = Category.query.all()
    return render_template('admin/products.html', products=products, categories=categories)

@admin_bp.route('/product/add', methods=['POST'])
def add_product():
    data = request.form
    new_prod = Product(
        title=data.get('title'),
        description=data.get('description'),
        price=float(data.get('price')) if data.get('price') else 0.0,
        original_price=float(data.get('original_price')) if data.get('original_price') else None,
        category_id=int(data.get('category_id')),
        image_url=data.get('image_url', ''),
        stock=int(data.get('stock')) if data.get('stock') else 0
    )
    db.session.add(new_prod)
    db.session.commit()
    return redirect(url_for('admin.products_list'))

@admin_bp.route('/product/delete/<int:id>', methods=['POST'])
def delete_product(id):
    prod = Product.query.get_or_404(id)
    db.session.delete(prod)
    db.session.commit()
    return redirect(url_for('admin.products_list'))

@admin_bp.route('/categories', methods=['GET', 'POST'])
def manage_categories():
    if request.method == 'POST':
        name = request.form.get('name')
        image_url = request.form.get('image_url')
        new_cat = Category(name=name, image_url=image_url)
        db.session.add(new_cat)
        db.session.commit()
        return redirect(url_for('admin.manage_categories'))
        
    categories = Category.query.all()
    return render_template('admin/categories.html', categories=categories)

@admin_bp.route('/users', methods=['GET'])
def users_list():
    users = User.query.all()
    return render_template('admin/users.html', users=users)

@admin_bp.route('/orders', methods=['GET'])
def orders_list():
    orders = Order.query.order_by(Order.created_at.desc()).all()
    return render_template('admin/orders.html', orders=orders)

@admin_bp.route('/order/update_status/<int:id>', methods=['POST'])
def update_order_status(id):
    order = Order.query.get_or_404(id)
    new_status = request.form.get('status')
    if new_status in ['Placed', 'Shipped', 'Delivered']:
        order.status = new_status
        db.session.commit()
    return redirect(url_for('admin.orders_list'))
