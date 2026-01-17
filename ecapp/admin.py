from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import CustomUser,ProductModel,PurchaserModel,Notification


# Register your models here.
admin.site.register(ProductModel)
admin.site.register(PurchaserModel)
admin.site.register(Notification)

@admin.register(CustomUser)
class CustomUserAdmin(UserAdmin):
    # 一覧表示されるフィールド
    list_display = ('username', 'email', 'phone_number', 'is_staff')

    # フィルタ
    list_filter = ('is_staff', 'is_superuser', 'is_active')

    # 編集ページに追加フィールドを表示
    fieldsets = UserAdmin.fieldsets + (
        ('追加情報', {
            'fields': ('phone_number', 'profile_image', 'liked_products'),
        }),
    )

    # 新規作成画面にも追加
    add_fieldsets = UserAdmin.add_fieldsets + (
        ('追加情報', {
            'fields': ('phone_number', 'profile_image'),
        }),
    )

    search_fields = ('username', 'email', 'phone_number')
    ordering = ('username',)