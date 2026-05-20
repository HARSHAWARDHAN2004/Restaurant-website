from django.urls import path
from myapp import views

urlpatterns = [

    # ---------------- USER SIDE ----------------
    path('', views.dashboard, name='dashboard'),
    path('signup/', views.signup_view, name='signup'),
    path('verify_otp/', views.verify_otp, name='verify_otp'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('home/', views.home, name='home'),
    path('login/', views.login_view, name='loginfrom'),
    path('logout/', views.logout_view, name='logout_view'),

    path('product/<int:id>/', views.product_detail, name='product_detail'),
    path('add-to-cart/<int:product_id>/', views.add_to_cart, name='add_to_cart'),
    path('cart/', views.Cart_View, name='cart'),
    path('remove-cart/<int:cart_id>/', views.remove_views, name='remove_cart'),

    path('about/', views.About, name='about'),
    path('services/', views.Services, name='services'),
    path('contact/', views.Contact, name='contact'),

    path(
        'checkout/',
        views.checkout,
        name='checkout'
    ),

    path(
        'order-success/<int:order_id>/',
        views.order_success,
        name='order_success'
    ),

    # ---------------- ADMIN SIDE ----------------
    path('admin-login/', views.admin_login, name='admin_login'),
    path('admin-create/', views.admin_create, name='admin_create'),
    path('admin-list/', views.admin_list, name='admin_list'),

    path('admin-edit/<int:id>/', views.admin_inventory_edit, name='admin_inventory_edit'),
    path('admin-delete/<int:id>/', views.admin_inventory_delete, name='admin_inventory_delete'),

    path('admin-logout/', views.admin_logout, name='admin_logout'),
]