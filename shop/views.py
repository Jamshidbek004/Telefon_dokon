from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.http import HttpResponseForbidden
from .models import Product, Customer, Order, OrderItem
from .forms import ProductForm, CustomerForm
from .forms import OrderForm, OrderItemFormSet
from django.forms import inlineformset_factory
from .forms import OrderForm, OrderItemForm
# -------- LOGIN --------
def login_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            return redirect('dashboard')
        else:
            error = "Username yoki parol xato"
            return render(request, 'login.html', {'error': error})
    return render(request, 'login.html')


# -------- LOGOUT --------
@login_required
def logout_view(request):
    logout(request)
    return redirect('login')


# -------- DASHBOARD --------
@login_required
def dashboard(request):
    """
    Asosiy sahifa
    - Sotuvchi: Mahsulotlar va Mijozlar
    - Administrator: Hammasi
    """
    user = request.user
    context = {
        'is_admin': user.is_superuser,
        'total_products': Product.objects.count(),
        'total_customers': Customer.objects.count(),
        'total_orders': Order.objects.count(),
    }
    return render(request, 'dashboard.html', context)





# -------- CUSTOMER LIST --------
@login_required
def customer_list(request):
    customers = Customer.objects.all()
    user = request.user
    return render(request, 'customer_list.html', {'customers': customers, 'is_admin': user.is_superuser})


@login_required
def customer_add(request):
    if not request.user.is_superuser:
        return HttpResponseForbidden("Sizga ruxsat yo‘q")

    form = CustomerForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        form.save()
        return redirect('customer_list')

    return render(request, 'customer_add.html', {'form': form})


@login_required
def customer_edit(request, pk):
    if not request.user.is_superuser:
        return HttpResponseForbidden("Sizga ruxsat yo‘q")

    customer = get_object_or_404(Customer, pk=pk)
    form = CustomerForm(request.POST or None, instance=customer)
    if request.method == 'POST' and form.is_valid():
        form.save()
        return redirect('customer_list')

    return render(request, 'customer_add.html', {'form': form, 'edit': True})


@login_required
def customer_delete(request, pk):
    if not request.user.is_superuser:
        return HttpResponseForbidden("Sizga ruxsat yo‘q")

    customer = get_object_or_404(Customer, pk=pk)
    customer.delete()
    return redirect('customer_list')


# -------- ORDERS (FAQAT ADMIN) --------
@login_required
def order_list(request):
    orders = Order.objects.all()

    # Adminni tekshirish
    is_admin = request.user.is_superuser

    context = {
        'orders': orders,
        'is_admin': is_admin,  # bu template-da ishlaydi
    }
    return render(request, 'order_list.html', context)

@login_required
def order_add(request):
    if not request.user.is_superuser:
        return HttpResponseForbidden("Sizga ruxsat yo‘q")

    if request.method == 'POST':
        form = OrderForm(request.POST)
        formset = OrderItemFormSet(request.POST)
        if form.is_valid() and formset.is_valid():
            order = form.save()
            items = formset.save(commit=False)
            for item in items:
                item.order = order
                item.save()
            return redirect('order_list')
    else:
        form = OrderForm()
        formset = OrderItemFormSet()

    return render(request, 'order_add.html', {'form': form, 'formset': formset})

@login_required
def order_edit(request, pk):
    if not request.user.is_superuser:
        return HttpResponseForbidden("Sizga ruxsat yo‘q")

    order = get_object_or_404(Order, pk=pk)
    OrderItemFormSet = inlineformset_factory(Order, OrderItem, form=OrderItemForm, extra=0, can_delete=True)

    if request.method == 'POST':
        form = OrderForm(request.POST, instance=order)
        formset = OrderItemFormSet(request.POST, instance=order)
        if form.is_valid() and formset.is_valid():
            form.save()
            formset.save()
            return redirect('order_list')
    else:
        form = OrderForm(instance=order)
        formset = OrderItemFormSet(instance=order)

    is_admin = request.user.is_superuser
    return render(request, 'order_edit.html', {'form': form, 'formset': formset, 'is_admin': is_admin})



@login_required
def order_delete(request, pk):
    order = get_object_or_404(Order, pk=pk)
    if request.method == 'POST':
        order.delete()
        return redirect('order_list')
    is_admin = request.user.is_superuser
    return render(request, 'order_delete.html', {'order': order, 'is_admin': is_admin})

@login_required
def product_list(request):
    products = Product.objects.all()
    user = request.user
    return render(request, 'product_list.html', {'products': products, 'is_admin': user.is_superuser})


@login_required
def product_add(request):
    if not request.user.is_superuser:
        return HttpResponseForbidden("Sizga ruxsat yo‘q")

    form = ProductForm(request.POST or None)
    if form.is_valid():
        form.save()
        return redirect('product_list')

    return render(request, 'product_add.html', {'form': form})


@login_required
def product_edit(request, pk):
    if not request.user.is_superuser:
        return HttpResponseForbidden("Sizga ruxsat yo‘q")

    product = get_object_or_404(Product, pk=pk)
    form = ProductForm(request.POST or None, instance=product)
    if form.is_valid():
        form.save()
        return redirect('product_list')

    return render(request, 'product_add.html', {'form': form, 'edit': True})


@login_required
def product_delete(request, pk):
    if not request.user.is_superuser:
        return HttpResponseForbidden("Sizga ruxsat yo‘q")

    product = get_object_or_404(Product, pk=pk)
    product.delete()
    return redirect('product_list')

from django.db.models import Sum, Count, F
@login_required
def report_list(request):
    if not request.user.is_superuser:
        return HttpResponseForbidden("Sizga ruxsat yo‘q")

    # Jami buyurtmalar
    total_orders = Order.objects.count()
    # Jami savdo
    total_sales = Order.objects.aggregate(total=Sum('total_amount'))['total'] or 0
    # Eng ko‘p sotilgan mahsulotlar
    top_products = OrderItem.objects.values('product__name').annotate(
        total_qty=Sum('quantity')
    ).order_by('-total_qty')[:5]

    context = {
        'total_orders': total_orders,
        'total_sales': total_sales,
        'top_products': top_products,
        'is_admin': True
    }
    return render(request, 'report_list.html', context)