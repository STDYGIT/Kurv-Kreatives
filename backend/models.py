import enum
from datetime import datetime
from extensions import db


# ─── Enums ────────────────────────────────────────────────────────────────────

class OrderStatus(enum.Enum):
    ordered    = 'Ordered'
    received   = 'Received'
    dispatched = 'Dispatched'
    delivered  = 'Delivered'
    cancelled  = 'Cancelled'


# ─── Users & Addresses ────────────────────────────────────────────────────────

class User(db.Model):
    __tablename__ = 'users'

    id            = db.Column(db.Integer, primary_key=True)
    clerk_user_id = db.Column(db.String(128), unique=True, nullable=True, index=True)
    name          = db.Column(db.String(128), nullable=True)
    email         = db.Column(db.String(256), unique=True, nullable=False)
    phone         = db.Column(db.String(32), nullable=True)
    delivery_address = db.Column(db.Text, nullable=True)
    is_admin      = db.Column(db.Boolean, default=False, nullable=False)
    profile_image_url = db.Column(db.String(512), nullable=True)
    created_at    = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at    = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # relationships
    addresses = db.relationship('Address', back_populates='user', cascade='all, delete-orphan')
    cart      = db.relationship('Cart', back_populates='user', uselist=False, cascade='all, delete-orphan')
    orders    = db.relationship('Order', back_populates='user', cascade='all, delete-orphan')
    reviews   = db.relationship('Review', back_populates='user', cascade='all, delete-orphan')

    def to_dict(self):
        return {
            'id': self.id,
            'clerk_user_id': self.clerk_user_id,
            'name': self.name,
            'email': self.email,
            'phone': self.phone,
            'delivery_address': self.delivery_address,
            'profile_image_url': self.profile_image_url,
            'is_admin': self.is_admin,
            'created_at': self.created_at.isoformat(),
        }


class Address(db.Model):
    __tablename__ = 'addresses'

    id          = db.Column(db.Integer, primary_key=True)
    user_id     = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    label       = db.Column(db.String(64), default='Home')       # e.g. Home / Work
    street      = db.Column(db.Text, nullable=False)
    city        = db.Column(db.String(128), nullable=False)
    state       = db.Column(db.String(128), nullable=True)
    postal_code = db.Column(db.String(20), nullable=True)
    country     = db.Column(db.String(64), default='India')
    is_default  = db.Column(db.Boolean, default=False)
    created_at  = db.Column(db.DateTime, default=datetime.utcnow)

    user = db.relationship('User', back_populates='addresses')

    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'label': self.label,
            'street': self.street,
            'city': self.city,
            'state': self.state,
            'postal_code': self.postal_code,
            'country': self.country,
            'is_default': self.is_default,
        }


# ─── Categories ───────────────────────────────────────────────────────────────
# 
class Category(db.Model):
    __tablename__ = 'categories'

    id          = db.Column(db.Integer, primary_key=True)
    name        = db.Column(db.String(128), unique=True, nullable=False)
    slug        = db.Column(db.String(128), unique=True, nullable=False)
    description = db.Column(db.Text, nullable=True)
    is_active   = db.Column(db.Boolean, default=True, nullable=False)
    image_url   = db.Column(db.Text, nullable=True)
    sort_order  = db.Column(db.Integer, default=0, nullable=False)
    created_at  = db.Column(db.DateTime, default=datetime.utcnow)

    products = db.relationship('Product', back_populates='category', cascade='all, delete-orphan')

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'slug': self.slug,
            'description': self.description,
            'is_active': self.is_active,
            'image_url': self.image_url,
            'sort_order': self.sort_order,
        }


# ─── Products ─────────────────────────────────────────────────────────────────

class Product(db.Model):
    __tablename__ = 'products'

    id                = db.Column(db.Integer, primary_key=True)
    category_id       = db.Column(db.Integer, db.ForeignKey('categories.id'), nullable=True)
    name              = db.Column(db.String(256), nullable=False)
    tagline           = db.Column(db.String(256), nullable=True)
    description       = db.Column(db.Text, nullable=True)
    description_short = db.Column(db.Text, nullable=True)
    tags              = db.Column(db.String(512), nullable=True)  # comma-separated, max 7
    price             = db.Column(db.Numeric(10, 2), nullable=False)
    shipping_charge   = db.Column(db.Numeric(10, 2), default=0.00)
    stock             = db.Column(db.Integer, default=0)
    rating            = db.Column(db.Numeric(3, 2), default=0)
    review_count      = db.Column(db.Integer, default=0)
    is_active         = db.Column(db.Boolean, default=True)
    created_at        = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at        = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # relationships
    category   = db.relationship('Category', back_populates='products')
    images     = db.relationship('ProductImage', back_populates='product', cascade='all, delete-orphan', order_by='ProductImage.sort_order')
    attributes = db.relationship('ProductAttribute', back_populates='product', cascade='all, delete-orphan')
    reviews    = db.relationship('Review', back_populates='product', cascade='all, delete-orphan')

    def to_dict(self, full=False):
        tag_list = [t.strip() for t in (self.tags or '').split(',') if t.strip()]
        data = {
            'id': self.id,
            'category_id': self.category_id,
            'category': self.category.name if self.category else None,
            'name': self.name,
            'tagline': self.tagline,
            'description': self.description,
            'description_short': self.description_short,
            'tags': tag_list,
            'price': float(self.price),
            'shipping_charge': float(self.shipping_charge) if self.shipping_charge else 0.0,
            'stock': self.stock,
            'is_active': self.is_active,
            'images': [img.to_dict() for img in self.images],
            # convenience: first image as 'image'
            'image': self.images[0].url if self.images else None,
        }
        if full:
            data['attributes'] = [a.to_dict() for a in self.attributes]
        return data


class ProductImage(db.Model):
    __tablename__ = 'product_images'

    id                = db.Column(db.Integer, primary_key=True)
    product_id        = db.Column(db.Integer, db.ForeignKey('products.id'), nullable=False)
    url               = db.Column(db.Text, nullable=False)
    cloudinary_public_id = db.Column(db.String(256), nullable=True)
    sort_order        = db.Column(db.Integer, default=0)
    created_at        = db.Column(db.DateTime, default=datetime.utcnow)

    product = db.relationship('Product', back_populates='images')

    def to_dict(self):
        return {
            'id': self.id,
            'url': self.url,
            'cloudinary_public_id': self.cloudinary_public_id,
            'sort_order': self.sort_order,
        }


class ProductAttribute(db.Model):
    """Stores sizes, colours, or any key-value feature list for a product."""
    __tablename__ = 'product_attributes'

    id         = db.Column(db.Integer, primary_key=True)
    product_id = db.Column(db.Integer, db.ForeignKey('products.id'), nullable=False)
    attr_type  = db.Column(db.String(64), nullable=False)   # e.g. 'size', 'color', 'detail'
    value      = db.Column(db.String(256), nullable=False)

    product = db.relationship('Product', back_populates='attributes')

    def to_dict(self):
        return {
            'id': self.id,
            'attr_type': self.attr_type,
            'value': self.value,
        }


# ─── Cart ─────────────────────────────────────────────────────────────────────

class Cart(db.Model):
    __tablename__ = 'carts'

    id         = db.Column(db.Integer, primary_key=True)
    user_id    = db.Column(db.Integer, db.ForeignKey('users.id'), unique=True, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    user  = db.relationship('User', back_populates='cart')
    items = db.relationship('CartItem', back_populates='cart', cascade='all, delete-orphan')

    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'items': [item.to_dict() for item in self.items],
            'total': sum(item.price * item.quantity for item in self.items),
        }


class CartItem(db.Model):
    __tablename__ = 'cart_items'

    id             = db.Column(db.Integer, primary_key=True)
    cart_id        = db.Column(db.Integer, db.ForeignKey('carts.id'), nullable=False)
    product_id     = db.Column(db.Integer, db.ForeignKey('products.id'), nullable=False)
    quantity       = db.Column(db.Integer, default=1, nullable=False)
    size           = db.Column(db.String(64), nullable=True)
    color          = db.Column(db.String(64), nullable=True)
    custom_message = db.Column(db.Text, nullable=True)
    price          = db.Column(db.Numeric(10, 2), nullable=False)  # snapshot at add-time

    cart    = db.relationship('Cart', back_populates='items')
    product = db.relationship('Product')

    def to_dict(self):
        return {
            'id': self.id,
            'product_id': self.product_id,
            'product_name': self.product.name if self.product else None,
            'image': self.product.images[0].url if self.product and self.product.images else None,
            'quantity': self.quantity,
            'size': self.size,
            'color': self.color,
            'custom_message': self.custom_message,
            'price': float(self.price),
        }


# ─── Orders ───────────────────────────────────────────────────────────────────

class Order(db.Model):
    __tablename__ = 'orders'

    id             = db.Column(db.Integer, primary_key=True)
    order_ref      = db.Column(db.String(32), unique=True, nullable=False)  # e.g. KK-ABC123
    user_id        = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    # Guest checkout fields (stored even for auth users for easy display)
    customer_name  = db.Column(db.String(128), nullable=False)
    customer_email = db.Column(db.String(256), nullable=False)
    customer_phone = db.Column(db.String(32), nullable=True)
    delivery_address = db.Column(db.Text, nullable=False)
    payment_method = db.Column(db.String(32), default='cod')  # 'cod' | 'online'
    total_amount   = db.Column(db.Numeric(10, 2), nullable=False)
    status         = db.Column(db.Enum(OrderStatus), default=OrderStatus.ordered, nullable=False)
    partner_note   = db.Column(db.Text, nullable=True)
    tracking_number= db.Column(db.String(128), nullable=True)
    placed_at      = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at     = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    user  = db.relationship('User', back_populates='orders')
    items = db.relationship('OrderItem', back_populates='order', cascade='all, delete-orphan')

    def to_dict(self):
        return {
            'id': self.id,
            'order_ref': self.order_ref,
            'user_id': self.user_id,
            'customer_name': self.customer_name,
            'customer_email': self.customer_email,
            'customer_phone': self.customer_phone,
            'delivery_address': self.delivery_address,
            'payment_method': self.payment_method,
            'total_amount': float(self.total_amount),
            'status': self.status.value,
            'partner_note': self.partner_note,
            'tracking_number': self.tracking_number,
            'placed_at': self.placed_at.isoformat(),
            'updated_at': self.updated_at.isoformat(),
            'items': [item.to_dict() for item in self.items],
        }


class OrderItem(db.Model):
    __tablename__ = 'order_items'

    id             = db.Column(db.Integer, primary_key=True)
    order_id       = db.Column(db.Integer, db.ForeignKey('orders.id'), nullable=False)
    product_id     = db.Column(db.Integer, db.ForeignKey('products.id'), nullable=True)
    product_name   = db.Column(db.String(256), nullable=False)  # snapshot
    quantity       = db.Column(db.Integer, nullable=False)
    size           = db.Column(db.String(64), nullable=True)
    color          = db.Column(db.String(64), nullable=True)
    custom_message = db.Column(db.Text, nullable=True)
    unit_price     = db.Column(db.Numeric(10, 2), nullable=False)

    order   = db.relationship('Order', back_populates='items')
    product = db.relationship('Product')

    def to_dict(self):
        return {
            'id': self.id,
            'product_id': self.product_id,
            'product_name': self.product_name,
            'quantity': self.quantity,
            'size': self.size,
            'color': self.color,
            'custom_message': self.custom_message,
            'unit_price': float(self.unit_price),
            'subtotal': float(self.unit_price) * self.quantity,
        }


# ─── Reviews ──────────────────────────────────────────────────────────────────

class Review(db.Model):
    __tablename__ = 'reviews'

    id         = db.Column(db.Integer, primary_key=True)
    product_id = db.Column(db.Integer, db.ForeignKey('products.id'), nullable=False)
    user_id    = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    rating     = db.Column(db.Integer, nullable=False)          # 1–5
    title      = db.Column(db.String(256), nullable=True)
    body       = db.Column(db.Text, nullable=True)
    image_url  = db.Column(db.Text, nullable=True)              # Cloudinary URL
    cloudinary_public_id = db.Column(db.String(256), nullable=True)
    is_verified= db.Column(db.Boolean, default=False)           # verified purchase
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    product = db.relationship('Product', back_populates='reviews')
    user    = db.relationship('User', back_populates='reviews')

    def to_dict(self):
        return {
            'id': self.id,
            'product_id': self.product_id,
            'user_id': self.user_id,
            'reviewer_name': self.user.name if self.user else 'Anonymous',
            'rating': self.rating,
            'title': self.title,
            'body': self.body,
            'image_url': self.image_url,
            'is_verified': self.is_verified,
            'created_at': self.created_at.isoformat(),
        }


# ─── Admin Activity Log ───────────────────────────────────────────────────────

class AdminLog(db.Model):
    __tablename__ = 'admin_logs'

    id          = db.Column(db.Integer, primary_key=True)
    admin_id    = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    admin_name  = db.Column(db.String(128), nullable=True)   # snapshot at time of action
    admin_email = db.Column(db.String(256), nullable=True)   # snapshot at time of action
    action      = db.Column(db.String(64), nullable=False)   # e.g. 'order_confirmed'
    target_type = db.Column(db.String(64), nullable=True)    # e.g. 'order', 'product', 'user'
    target_id   = db.Column(db.Integer, nullable=True)       # e.g. order.id
    detail      = db.Column(db.Text, nullable=True)          # human-readable description
    created_at  = db.Column(db.DateTime, default=datetime.utcnow)

    admin = db.relationship('User', foreign_keys=[admin_id])

    def to_dict(self):
        return {
            'id': self.id,
            'admin_id': self.admin_id,
            'admin_name': self.admin_name or 'Unknown Admin',
            'admin_email': self.admin_email,
            'action': self.action,
            'target_type': self.target_type,
            'target_id': self.target_id,
            'detail': self.detail,
            'created_at': self.created_at.isoformat(),
        }


# ─── Site Settings ────────────────────────────────────────────────────────────

class SiteSetting(db.Model):
    __tablename__ = 'site_settings'

    id          = db.Column(db.Integer, primary_key=True)
    key         = db.Column(db.String(128), unique=True, nullable=False, index=True)
    value       = db.Column(db.Text, nullable=False) # Stores JSON string
    created_at  = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at  = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def to_dict(self):
        return {
            'id': self.id,
            'key': self.key,
            'value': self.value,
        }
