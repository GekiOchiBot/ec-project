from django.test import TestCase
from django.urls import reverse
from .models import ProductModel, CustomUser, Notification, PurchaserModel

class EcAppTests(TestCase):
    def setUp(self):
        # 1. ユーザーの作成
        self.user = CustomUser.objects.create_user(
            username='testuser', 
            password='password123'
        )
        self.other_user = CustomUser.objects.create_user(
            username='otheruser', 
            password='password123'
        )
        
        # 2. 商品の作成 (name, description, author が必須)
        self.product = ProductModel.objects.create(
            author=self.user,
            name='テスト商品',
            description='商品の説明です',
            price=1000
        )
        
        # 3. 通知の作成
        self.notification = Notification.objects.create(
            user=self.user,
            title='テスト通知',
            message='通知の内容です',
            type=Notification.Type.SYSTEM
        )

    # --- 認証系のテスト ---
    def test_login_success(self):
        """ログインビューのPOSTデータ名に合わせてテスト"""
        response = self.client.post(reverse('login'), {
            'username_data': 'testuser', # views.py で username_data を取得しているため
            'password_data': 'password123'
        })
        self.assertRedirects(response, reverse('home'))

    # --- いいね機能のテスト ---
    def test_goodview_logic(self):
        """url名 'goodview' を使用"""
        self.client.login(username='testuser', password='password123')
        
        # いいね実行
        response = self.client.get(reverse('goodview', kwargs={'pk': self.product.pk}))
        
        self.product.refresh_from_db()
        self.assertEqual(self.product.good_count, 1)
        # ユーザーの多対多リレーションを確認
        self.assertTrue(self.user.liked_products.filter(pk=self.product.pk).exists())

    # --- 購入処理のテスト ---
    def test_purchase_form_submission(self):
        """購入フォーム送信後にPurchaserModelが作成されるか"""
        self.client.login(username='testuser', password='password123')
        data = {
            'post_code': '123-4567',
            'address': '東京都渋谷区',
            'message': 'よろしくお願いします'
        }
        # URL名 'purchase_product' を使用
        response = self.client.post(reverse('purchase_product', kwargs={'pk': self.product.pk}), data)
        
        # 成功すると redirect('in_purchase_view', pk) される
        self.assertEqual(response.status_code, 302)
        self.assertEqual(PurchaserModel.objects.count(), 1)

    # --- 通知詳細のテスト ---
    def test_notification_detail_sets_read(self):
        """NotificationDetailView の get_object で is_read が True になるか"""
        self.client.login(username='testuser', password='password123')
        
        self.assertFalse(self.notification.is_read)
        
        # 詳細ページにアクセス
        response = self.client.get(reverse('notification_detail', kwargs={'pk': self.notification.pk}))
        
        self.notification.refresh_from_db()
        self.assertTrue(self.notification.is_read)

    # --- アクセス制限のテスト ---
    def test_login_success(self):
            """ログイン成功後のリダイレクト先(Home)のレンダリングまでチェック"""
            response = self.client.post(reverse('login'), {
                'username_data': 'testuser',
                'password_data': 'password123'
            }, follow=True) # follow=True にするとリダイレクト先でエラーが起きているか検知しやすくなります
            self.assertEqual(response.status_code, 200)
            self.assertTrue(response.context['user'].is_authenticated)

    def test_product_view_redirects_for_anonymous(self):
        """二重リダイレクトを考慮したテスト"""
        response = self.client.get(reverse('product_view', kwargs={'pk': self.product.pk}))
        # required_login 自体も 302 を返すので target_status_code を 302 に
        self.assertRedirects(response, reverse('required_login'), target_status_code=302)