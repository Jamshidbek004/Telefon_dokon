from django.contrib import admin
from .models import Product, Customer, Employee, Order, OrderItem


# -------- Product Admin --------
@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('name', 'brand', 'model', 'price', 'stock')
    list_filter = ('brand',)
    search_fields = ('name', 'brand', 'model')
    list_editable = ('price', 'stock')
    ordering = ('brand',)


# -------- Customer Admin --------
@admin.register(Customer)
class CustomerAdmin(admin.ModelAdmin):
    list_display = ('first_name', 'last_name', 'phone_number', 'email')
    search_fields = ('first_name', 'last_name', 'phone_number')


# -------- Employee Admin --------
@admin.register(Employee)
class EmployeeAdmin(admin.ModelAdmin):
    list_display = ('first_name', 'last_name', 'role', 'username')
    search_fields = ('first_name', 'last_name', 'username')
    list_filter = ('role',)


# -------- OrderItem Inline --------
class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 1


# -------- Order Admin --------
@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('id', 'customer', 'employee', 'order_date', 'status', 'total_amount')
    list_filter = ('status', 'order_date')
    search_fields = ('customer__first_name', 'customer__last_name')
    date_hierarchy = 'order_date'
    inlines = [OrderItemInline]
