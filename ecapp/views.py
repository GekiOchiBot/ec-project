from django.shortcuts import render, redirect, get_object_or_404
from django.views.generic import ListView,DetailView
from django.db import IntegrityError
from .models import ProductModel, CustomUser, PurchaserModel,Notification
from .forms import PurchaseForm,ListForm
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.urls import reverse_lazy
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin

'''
出品機能
'''


# Create your views here.
class HomeView(ListView):
    paginate_by = 12
    template_name = "home.html"
    model = ProductModel
    ordering = ['-id']  # 新しい順に並べる
    
    def get_queryset(self):
        query = self.request.GET.get('query')

        if query:
            product_list = ProductModel.objects.filter(
                name__icontains=query)
        else:
            product_list = ProductModel.objects.all()
        return product_list


class ProductView(LoginRequiredMixin, DetailView):
    template_name = "product_view.html"
    model = ProductModel
    login_url = 'required_login'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["is_liked"] = self.request.user.liked_products.filter(
            pk=self.get_object().pk
        ).exists()
        return context
    
class PurchaseView(LoginRequiredMixin, DetailView):
    template_name = "purchase_product.html"
    model = ProductModel
    login_url = 'required_login'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["is_liked"] = self.request.user.liked_products.filter(
            pk=self.get_object().pk
        ).exists()
        return context
    
def purchase_form(request, pk):
    product = get_object_or_404(ProductModel, pk=pk)
    if request.method == 'POST':
        form = PurchaseForm(request.POST)
        if form.is_valid():
            purchaser = PurchaserModel()
            purchaser.purchaser = request.user
            purchaser.post_code = form.cleaned_data['post_code']
            purchaser.address = form.cleaned_data['address']
            purchaser.product = get_object_or_404(ProductModel, pk=pk)
            purchaser.message = form.cleaned_data['message']
            purchaser.save()
            return redirect('in_purchase_view',pk)

    else:
        form = PurchaseForm()

    return render(request, 'purchase_product.html', {'form': form, "object":product})  
    
def list_form(request):
    if request.method == 'POST':
        form = ListForm(request.POST)
        if form.is_valid():
            product = ProductModel()
            product.author = request.user
            product.name = form.cleaned_data['name']
            product.description = form.cleaned_data['description']
            product.price = form.cleaned_data['price']
            product.product_image = request.FILES['product_image']
            product.save()
            return redirect('home')

    else:
        form = ListForm()

    return render(request, 'list_product.html', {'form': form})  
    
def inpurchaseview(request,pk):
    product = get_object_or_404(ProductModel, pk=pk)
    user = request.user

    if not product.soldout:
        product.bought_user = user
        product.soldout = True
        
        notif = Notification()
        notif.user = product.author
        notif.title = f"{product.name}が購入されました！"
        notif.message = f"{product.name}が購入されました！\n購入者からのメッセージ:「{product.purchase_model.message}」"
        notif.type = Notification.Type.SYSTEM
        notif.save()
        
    else:
        return redirect("home")
    product.save()

    return redirect("home")


def redirecthome(request):
    return redirect("home")

def signupview(request):
    if request.method == "POST":
        name = request.POST.get("username_data")
        password = request.POST.get("password_data")
        try:
            user = CustomUser.objects.create_user(name, '', password)
            return redirect('login')
        except IntegrityError:
            return render(request, 'signup.html', {'error':"このユーザーはすでに登録されています。"})
            
    else:
        print("GET method")
    return render(request, 'signup.html', {})

def loginview(request):
    if request.method == "POST":
        name = request.POST.get("username_data")
        password = request.POST.get("password_data")
        user = authenticate(request, username=name, password=password)
        if user is not None:
            login(request, user)
            return redirect('home')
        else:
            messages.error(request,"ユーザー名かパスワードが間違っています。")
            return render(request, 'login.html')
            
    else:
        print("GET method")
    return render(request, 'login.html')

def requiredloginview(request):
    messages.error(request,"ログインしてください。")
    return redirect("login")

@login_required
def edit_profile(request, pk):
    if request.method == "POST":
        user = CustomUser.objects.get(pk=pk)
        if request.POST.get("form_data_type") == "image_data":
            user.profile_image = request.FILES.get("profile_image_data")
        else:
            user.username = request.POST.get("username_data")
            user.email = request.POST.get("email_data")
            user.phone_number = request.POST.get("phone_number_data")
            return redirect("account",pk)
        user.save()
    return redirect("edit_account",pk)

@login_required
def logoutview(request):
    logout(request)
    return redirect('home')

def goodview(request, pk):
    product = get_object_or_404(ProductModel, pk=pk)
    user = request.user

    # いいね済みか確認
    if product.liked_by_users.filter(id=user.id).exists():
        user.liked_products.remove(product)
        product.good_count-=1
    else:
        user.liked_products.add(product)
        product.good_count+=1
    product.save()

    return redirect("product_view", pk)
    
    
class OtherAccountView(DetailView):
    template_name = "other_account.html"
    model = CustomUser
    
class AccountView(DetailView):
    template_name = "account.html"
    model = CustomUser

class SellingListView(ListView):
    template_name = "selling_list.html"
    model = ProductModel
    paginate_by=12
    ordering = ['-id']  # 新しい順に並べる
    
    def get_queryset(self):
        selling = CustomUser.objects.get(pk=self.kwargs.get('pk')).products.all()
        query = self.request.GET.get('query')

        if query:
            product_list = selling.filter(
                name__icontains=query)
        else:
            product_list = selling
        return product_list

class GoodListView(ListView):
    template_name = "good_list.html"
    model = ProductModel
    paginate_by=12
    ordering = ['-id']  # 新しい順に並べる

    def get_queryset(self):
        good_list = CustomUser.objects.get(pk=self.kwargs.get('pk')).liked_products.all()
        query = self.request.GET.get('query')

        if query:
            product_list = good_list.filter(
                name__icontains=query)
        else:
            product_list = good_list
        return product_list

class NotificationListView(ListView):
    template_name = "notification_list.html"
    model = Notification

    def get_queryset(self):
        return self.request.user.notifications.all()

class NotificationDetailView(DetailView):
    template_name = "notification_detail.html"
    model = Notification
    
    def get_object(self, queryset=None):
        object = super().get_object()
        object.is_read = True
        object.save()
        return object
    
    
class EditAccountView(DetailView):
    template_name = "edit_account.html"
    model = CustomUser