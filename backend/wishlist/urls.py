from django.urls import path
from .views import WishlistView, ToggleWishlistView, RemoveWishlistItemView, MoveWishlistToCartView

urlpatterns = [
    path('', WishlistView.as_view(), name='wishlist'),
    path('toggle/', ToggleWishlistView.as_view(), name='wishlist_toggle'),
    path('item/<int:item_id>/', RemoveWishlistItemView.as_view(), name='wishlist_remove_item'),
    path('item/<int:item_id>/move-to-cart/', MoveWishlistToCartView.as_view(), name='wishlist_move_to_cart'),
]
