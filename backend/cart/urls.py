from django.urls import path
from .views import (
    CartView,
    AddToCartView,
    UpdateCartItemView,
    RemoveCartItemView,
    ClearCartView
)

urlpatterns = [
    path('', CartView.as_view(), name='cart'),
    path('add/', AddToCartView.as_view(), name='cart_add'),
    path('item/<int:item_id>/', UpdateCartItemView.as_view(), name='cart_update_item'),
    path('item/<int:item_id>/delete/', RemoveCartItemView.as_view(), name='cart_remove_item'),
    path('clear/', ClearCartView.as_view(), name='cart_clear'),
]
