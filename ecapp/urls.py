from django.urls import path,include
from .views import HomeView,ProductView,OtherAccountView,SellingListView,AccountView,GoodListView,NotificationListView,NotificationDetailView,EditAccountView,signupview,loginview,logoutview,edit_profile,goodview,redirecthome,requiredloginview,inpurchaseview,purchase_form,list_form
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path("",redirecthome),
    path("home/",HomeView.as_view(),name="home"),
    path("product_view/<int:pk>",ProductView.as_view(),name="product_view"),
    path("in_purchase_view/<int:pk>",inpurchaseview,name="in_purchase_view"),
    path("purchase_product/<int:pk>",purchase_form,name="purchase_product"),
    path("list_product/",list_form,name="list_product"),
    path("goodview/<int:pk>",goodview,name="goodview"),
    path("signup/",signupview,name="signup"),
    path("requiredlogin/",requiredloginview,name="required_login"),
    path("login/",loginview,name="login"),
    path('logout/', logoutview, name="logout"),
    path("other_account/<int:pk>",OtherAccountView.as_view(),name="other_account"),
    path("account/<int:pk>",AccountView.as_view(),name="account"),
    path("good_list/<int:pk>",GoodListView.as_view(),name="good_list"),
    path("selling_list/<int:pk>",SellingListView.as_view(),name="selling_list"),
    path("notification_list/<int:pk>",NotificationListView.as_view(),name="notification_list"),
    path("notification_detail/<int:pk>",NotificationDetailView.as_view(),name="notification_detail"),
    path("edit_account/<int:pk>",EditAccountView.as_view(),name="edit_account"),
    path("edit_profile/<int:pk>",edit_profile,name="edit_profile")
] + static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
