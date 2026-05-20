
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.hashers import make_password,check_password
from myapp.forms import SignupForm,LoginFrom
from django.core.paginator import Paginator
from .models import User, Cart, Order, OrderItem, ContactMessage,Product

from twilio.rest import Client
import random
import requests

from django.conf import settings
from django.shortcuts import render, redirect
from django.http import HttpResponse


# Twilio credentials

account_sid =  "YOUR_TWILIO_SID"
auth_token =  "YOUR_TWILIO_AUTH_TOKEN"
twilio_number = "+1234567890"

client = Client(account_sid, auth_token)


def signup_view(request):

    if request.method == 'POST':

        form = SignupForm(request.POST)

        if form.is_valid():

            # Password Match Check
            if form.cleaned_data['password'] != form.cleaned_data['confirm_password']:

                return render(
                    request,
                    'myapp/signup.html',
                    {
                        'form': form,
                        'error': "Passwords do not match"
                    }
                )

            # Generate OTP
            otp = random.randint(1000, 9999)

            # Create User
            user = User.objects.create(
                username=form.cleaned_data['username'],
                email=form.cleaned_data['email'],
                phone=form.cleaned_data['phone'],
                password=make_password(form.cleaned_data['password'])
            )

            # Save OTP in Session
            request.session['otp'] = str(otp)
            request.session['user_id'] = user.id
            request.session['phone'] = form.cleaned_data['phone']

            # Send OTP SMS
            client.messages.create(
                body=f'Your OTP is {otp}',
                from_=twilio_number,
                to=form.cleaned_data['phone']
            )

            return redirect('verify_otp')

        else:
            print(form.errors)

    else:
        form = SignupForm()

    return render(request, 'myapp/signup.html', {'form': form})


def verify_otp(request):

    if request.method == "POST":

        session_otp = request.session.get('otp')

        user_otp = request.POST.get('otp')

        if session_otp == user_otp:

            return redirect('dashboard')

        else:

            return render(
                request,
                'myapp/verify_otp.html',
                {
                    'error': 'Invalid OTP'
                }
            )

    return render(request, 'myapp/verify_otp.html')


def logout_view(request):
    request.session.flush()
    return redirect('loginfrom')

def login_view(request):
    if request.method == 'POST':
        form = LoginFrom(request.POST)
        if form.is_valid():
            try:
                user = User.objects.get(username=form.cleaned_data['username'])
                if check_password(form.cleaned_data['password'], user.password):
                    request.session['user_id'] = user.id
                    return redirect('dashboard')
                else:
                    return render(request, 'myapp/login.html', {'form': form, 'error': 'Invalid password'})
            except User.DoesNotExist:
                return render(request, 'myapp/login.html', {'form': form, 'error': 'User not found'})
    else:
        form =LoginFrom()

    return render(request, 'myapp/login.html', {'form': form})



def dashboard(request):

    user_id = request.session.get('user_id')

    if not user_id:

        return redirect('signup')

    user = User.objects.get(id=user_id)

    return render(
        request,
        'myapp/dashboard.html',
        {
            'user': user
        }
    )






def home(request):
    product_list = Product.objects.all()

    paginator = Paginator(product_list, 6)  # 6 products per page

    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    return render(request, 'myapp/home.html', {
        'page_obj': page_obj
    })


def product_detail(request, id):

    product = get_object_or_404(Product, id=id)

    return render(request, 'myapp/product_detail.html',
                  {'product': product})



def add_to_cart(request, product_id):

    user_id = request.session.get('user_id')

    # If user not logged in
    if not user_id:
        return redirect('loginfrom')

    user = User.objects.get(id=user_id)
    product = Product.objects.get(id=product_id)

    # Check product already exists in cart
    cart_item = Cart.objects.filter(
        user=user,
        product=product
    ).first()

    if cart_item:
        cart_item.quantity += 1
        cart_item.save()

    else:
        Cart.objects.create(
            user=user,
            product=product,
            quantity=1
        )

    return redirect('cart')

def About(request):
    return render(request,'myapp/about.html')


def Services(request):
    return render(request,'myapp/service.html')


def Contact(request):

    success = False

    if request.method == "POST":

        name = request.POST.get('name')
        email = request.POST.get('email')
        phone = request.POST.get('phone')
        message = request.POST.get('message')

        ContactMessage.objects.create(
            name=name,
            email=email,
            phone=phone,
            message=message
        )

        success = True

    return render(request, 'myapp/contact.html', {'success': success}) 





def Cart_View(request):

    user_id = request.session.get('user_id')

    if not user_id:
        return redirect('loginfrom')

    user = User.objects.get(id=user_id)

    cart_items = Cart.objects.filter(user=user)

    total = 0

    for item in cart_items:
        total += item.total   # ✅ now works

    return render(request, 'myapp/cart.html', {
        'cart_items': cart_items,
        'total': total
    })


def remove_views(request, cart_id):

    item = Cart.objects.get(id=cart_id)

    item.delete()

    return redirect('cart')









# ================================
# CHECKOUT VIEW
# ================================

def checkout(request):

    # LOGIN CHECK
    user_id = request.session.get('user_id')

    if not user_id:
        return redirect('loginfrom')

    # USER
    user = User.objects.get(id=user_id)

    # CART ITEMS
    cart_items = Cart.objects.filter(user=user)

    # TOTAL
    total = 0

    for item in cart_items:
        total += item.product.price * item.quantity

    # PLACE ORDER
    if request.method == "POST":

        name = request.POST.get('name')
        email = request.POST.get('email')
        phone = request.POST.get('phone')
        address = request.POST.get('address')

        # CREATE ORDER
        order = Order.objects.create(
            user=user,
            name=name,
            email=email,
            phone=phone,
            address=address,
            total_amount=total
        )

        # CREATE ORDER ITEMS
        for item in cart_items:

            OrderItem.objects.create(
                order=order,
                product=item.product,
                quantity=item.quantity,
                price=item.product.price
            )

        # CASHFREE HEADERS
        headers = {
            "accept": "application/json",
            "content-type": "application/json",
            "x-api-version": "2022-09-01",
            "x-client-id": settings.CASHFREE_APP_ID,
            "x-client-secret": settings.CASHFREE_SECRET_KEY
        }

        # CASHFREE PAYLOAD
        payload = {

            "order_id": f"order_{order.id}",

            "order_amount": float(total),

            "order_currency": "INR",

            "customer_details": {

                "customer_id": str(user.id),

                "customer_name": name,

                "customer_email": email,

                "customer_phone": phone
            },

            "order_meta": {

                "return_url":
                f"http://127.0.0.1:8000/order-success/{order.id}/"
            }
        }

        # API REQUEST
        response = requests.post(
            "https://sandbox.cashfree.com/pg/orders",
            json=payload,
            headers=headers
        )

        data = response.json()

        print(data)

        # PAYMENT PAGE
        if "payment_session_id" in data:

            # CLEAR CART
            cart_items.delete()

            return render(request, "myapp/payment.html", {

                "payment_session_id":
                data["payment_session_id"],

                "total":
                total
            })

        return HttpResponse(data)

    # PAGE LOAD
    return render(request, 'myapp/checkout.html', {

        'cart_items': cart_items,

        'total': total,

        'user': user
    })


# ================================
# ORDER SUCCESS
# ================================

def order_success(request, order_id):

    # LOGIN CHECK
    user_id = request.session.get('user_id')

    if not user_id:
        return redirect('loginfrom')

    user = User.objects.get(id=user_id)

    # GET ORDER
    order = Order.objects.get(id=order_id, user=user)

    # SEND SMS
    try:

        client.messages.create(

            body=f"Your order #{order.id} has been placed successfully! Total: ₹{order.total_amount}",

            from_=twilio_number,

            to=order.phone
        )

    except Exception as e:

        print(e)

    return render(request, 'myapp/order_success.html', {

        'order': order
    })

    user_id = request.session.get('user_id')

    if not user_id:
        return redirect('loginfrom')

    user = User.objects.get(id=user_id)

    #  FIRST get order
    order = Order.objects.get(id=order_id, user=user)

    #  THEN send SMS
    client.messages.create(
        body=f"Your order #{order.id} has been placed successfully! Total: ₹{order.total_amount}",
        from_=twilio_number,
        to=user.phone
    )

    return render(request, 'myapp/order_success.html', {
        'order': order
    })

# ===========================================CURD============================================
# admin




# ===================== ADMIN LOGIN =====================
def admin_login(request):

    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")

        if username == "admin" and password == "abc":
            request.session["admin_logged_in"] = True
            return redirect("admin_create")
        else:
            return render(request, "myapp/admin_login.html", {
                "error": "Invalid credentials"
            })

    return render(request, "myapp/admin_login.html")


# ===================== ADMIN CREATE =====================
def admin_create(request):

    if not request.session.get("admin_logged_in"):
        return redirect("admin_login")

    if request.method == "POST":

        name = request.POST.get("name")
        price = request.POST.get("price")
        description = request.POST.get("description")
        image = request.FILES.get("image")

        # safety check (IMPORTANT)
        if not name or not price:
            return render(request, "myapp/admin_create.html", {
                "error": "Name and Price are required"
            })

        Product.objects.create(
            name=name,
            price=price,
            description=description,
            image=image
        )

        return redirect("admin_list")

    return render(request, "myapp/admin_create.html")

# ===================== ADMIN LIST =====================
def admin_list(request):

    if not request.session.get("admin_logged_in"):
        return redirect("admin_login")

    inventory = Product.objects.all()

    search = request.GET.get('search')

    if search:
        inventory = Product.objects.filter(name__icontains=search)

    return render(request, "myapp/admin_list.html", {
        "inventory": inventory
    })

# ===================== ADMIN EDIT =====================
def admin_inventory_edit(request, id):

    if not request.session.get("admin_logged_in"):
        return redirect("admin_login")

    item = get_object_or_404(Product, id=id)

    if request.method == "POST":

        item.name = request.POST.get("name")
        item.price = request.POST.get("price")
        item.description = request.POST.get("description")

        if request.FILES.get("image"):
            item.image = request.FILES.get("image")

        item.save()

        return redirect("admin_list")

    return render(request, "myapp/admin_edit.html", {"Inv": item})
# ===================== ADMIN DELETE =====================
def admin_inventory_delete(request, id):

    if not request.session.get("admin_logged_in"):
        return redirect("admin_login")

    item = get_object_or_404(Product, id=id)
    item.delete()

    return redirect("admin_list")

# ===================== ADMIN LOGOUT =====================
def admin_logout(request):
    request.session.flush()
    return redirect("admin_login")