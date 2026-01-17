from django.db import models
from ecproject import settings
from django.contrib.auth.models import AbstractUser

# Create your models here.
class ProductModel(models.Model):
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='products')
    price = models.IntegerField()
    name = models.CharField(max_length=100)
    description = models.TextField()
    soldout = models.BooleanField(blank=True,default=False)
    good_count = models.IntegerField(null = True, blank=True,default=0)
    product_image = models.ImageField(upload_to="product_images/",null=True,blank=True)
    bought_user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='bought_products',null=True,blank=True)
    
    def __str__(self):
        return f"{self.author} - {self.name}"

class PurchaserModel(models.Model):
    purchaser = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='purchase')
    post_code = models.CharField(max_length=8)
    address = models.CharField(max_length=100)
    message = models.CharField(max_length=1000)
    product = models.OneToOneField(ProductModel, on_delete=models.CASCADE, related_name='purchase_model')
    def __str__(self):
        return f"{self.product} bought by {self.purchaser}"

class CustomUser(AbstractUser):
    phone_number = models.CharField(max_length=15, unique=False, null=False, blank=True, default="")
    profile_image = models.ImageField(upload_to='profile_images/' , null=True)
    liked_products = models.ManyToManyField(
        'ProductModel',  # モデル名を文字列で指定（循環参照防止）
        related_name='liked_by_users',  # Product からも参照可能に
        blank=True
    )
    
class Notification(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="notifications"
    )

    title = models.CharField(max_length=100)
    message = models.TextField()

    is_read = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)

    # あると便利
    url = models.URLField(blank=True, null=True)
    
    class Type(models.TextChoices):
        LIKE = "like", "いいね"
        COMMENT = "comment", "コメント"
        SYSTEM = "notification", "お知らせ"

    type = models.CharField(
        max_length=20,
        choices=Type.choices
    )

    def __str__(self):
        return f"{self.user} - {self.title}"