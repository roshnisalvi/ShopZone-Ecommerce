from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from .models import Product, Order, OrderItem, Review, Wishlist, Payment
from .models import Review
import uuid

def home(request):
    products = Product.objects.all()

    search = request.GET.get('search')
    category = request.GET.get('category')

    if search:
        products = products.filter(name__icontains=search)

    if category:
        products = products.filter(category__iexact=category)

    categories = Product.objects.exclude(
        category=''
    ).values_list('category', flat=True).distinct()

    return render(request, 'home.html', {
        'products': products,
        'categories': categories,
        'search': search,
        'selected_category': category
    })

def home(request):
    products = Product.objects.all()

    search = request.GET.get('search')
    category = request.GET.get('category')
    sort = request.GET.get('sort')

    if search:
        products = products.filter(name__icontains=search)

    if category:
        products = products.filter(category__iexact=category)

    if sort == 'low':
        products = products.order_by('price')

    elif sort == 'high':
        products = products.order_by('-price')

    categories = Product.objects.exclude(
        category=''
    ).values_list('category', flat=True).distinct()

    return render(request, 'home.html', {
        'products': products,
        'categories': categories,
        'search': search,
        'selected_category': category,
        'sort': sort
    })

def product_detail(request, product_id):
    product = get_object_or_404(Product, id=product_id)

    reviews = product.reviews.all().order_by('-created_at')

    return render(request, 'product_detail.html', {
        'product': product,
        'reviews': reviews
    })



def add_to_cart(request, product_id):

    # Check whether user is logged in
    if not request.user.is_authenticated:
        return redirect('login')

    if request.method == 'POST':
        product = get_object_or_404(Product, id=product_id)

        cart = request.session.get('cart', {})
        product_id = str(product.id)

        if product_id in cart:
            cart[product_id] += 1
        else:
            cart[product_id] = 1

        request.session['cart'] = cart

    return redirect('home')



def cart(request):

    cart_data = request.session.get('cart', {})

    cart_items = []
    total = 0

    for product_id, quantity in cart_data.items():

        product = get_object_or_404(Product, id=product_id)

        subtotal = product.price * quantity

        cart_items.append({
            'product': product,
            'quantity': quantity,
            'subtotal': subtotal
        })

        total += subtotal

    return render(request, 'cart.html', {
        'cart_items': cart_items,
        'total': total
    })


def remove_from_cart(request, product_id):

    if request.method == 'POST':

        cart_data = request.session.get('cart', {})

        cart_data.pop(str(product_id), None)

        request.session['cart'] = cart_data

    return redirect('cart')

from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import login
from django.shortcuts import render, redirect

def signup(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)

        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('home')
    else:
        form = UserCreationForm()

    return render(request, 'registration/signup.html', {'form': form})



@login_required(login_url='login')
def checkout(request):
    cart = request.session.get('cart', {})
    products = Product.objects.filter(id__in=cart.keys())

    total = 0

    for product in products:
        quantity = cart[str(product.id)]
        total += product.price * quantity

    if request.method == 'POST':
        if not products.exists():
            return redirect('cart')

        name = request.POST.get('name')
        phone = request.POST.get('phone')
        address = request.POST.get('address')

        if name and phone and address:

            order = Order.objects.create(
                user=request.user,
                name=name,
                phone=phone,
                address=address,
                total_amount=total
            )

            for product in products:
                quantity = cart[str(product.id)]

                OrderItem.objects.create(
                    order=order,
                    product=product,
                    quantity=quantity,
                    price=product.price
                )

            # Redirect to Payment Page
            return redirect('payment', order_id=order.id)

    cart_items = []

    for product in products:
        quantity = cart[str(product.id)]
        subtotal = product.price * quantity

        cart_items.append({
            'product': product,
            'quantity': quantity,
            'subtotal': subtotal
        })

    return render(request, 'checkout.html', {
        'cart_items': cart_items,
        'total': total
    })


@login_required(login_url='login')
def my_orders(request):
    orders = Order.objects.filter(
        user=request.user
    ).order_by('-created_at')

    return render(request, 'my_orders.html', {
        'orders': orders
    })
@login_required(login_url='login')
def add_review(request, product_id):

    if request.method == 'POST':

        product = get_object_or_404(Product, id=product_id)

        rating = request.POST.get('rating')
        comment = request.POST.get('comment')

        Review.objects.update_or_create(
            user=request.user,
            product=product,
            defaults={
                'rating': rating,
                'comment': comment
            }
        )

        return redirect('product_detail', product_id=product.id)
@login_required(login_url='login')
def add_to_wishlist(request, product_id):

    product = get_object_or_404(Product, id=product_id)

    wishlist_item, created = Wishlist.objects.get_or_create(
        user=request.user,
        product=product
    )

    if not created:
        wishlist_item.delete()

    return redirect('wishlist')


@login_required(login_url='login')
def wishlist(request):

    wishlist_items = Wishlist.objects.filter(
        user=request.user
    ).select_related('product')

    return render(request, 'wishlist.html', {
        'wishlist_items': wishlist_items
    })

@login_required(login_url='login')
def payment(request, order_id):
    order = get_object_or_404(
        Order,
        id=order_id,
        user=request.user
    )

    if request.method == 'POST':
        payment_method = request.POST.get('payment_method')
        payment_status = request.POST.get('payment_status')

        if payment_method not in ['UPI Demo', 'Card Demo']:
            return redirect('payment', order_id=order.id)

        if payment_status not in ['Success', 'Failed']:
            return redirect('payment', order_id=order.id)

        transaction_id = 'SZ' + uuid.uuid4().hex[:12].upper()

        Payment.objects.update_or_create(
               order=order,
               defaults={
                        'transaction_id': transaction_id,
                        'payment_method': payment_method,
                        'amount': order.total_amount,
                        'status': payment_status
                    }
        )

        if payment_status == 'Success':
            order.status = 'Confirmed'
            order.save()

            request.session['cart'] = {}

        return render(request, 'payment_result.html', {
            'order': order,
            'payment_status': payment_status,
            'transaction_id': transaction_id
        })

    return render(request, 'payment.html', {
        'order': order
    })
