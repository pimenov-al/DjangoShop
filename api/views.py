from django.contrib.auth.decorators import permission_required
from django.shortcuts import render
from django.contrib.admin import action
from rest_framework import viewsets, permissions
from rest_framework.decorators import action
from rest_framework.generics import get_object_or_404
from rest_framework.response import Response

from api.models import (ApiUser,
                        Purchase,
                        Sale,
                        Storage,
                        Product
                        )
from api.serializers import (UserSerializer,
                             PurchaseSerializer,
                             SaleSerializer,
                             StorageSerializer,
                             ProductSerializer
                             )
from api.models import (ApiUser,
                        Storage,
                        Sale,
                        Product,
                        Purchase
                        )

# Create your views here.

# смотрим юзеров
class UserModelViewSet(viewsets.ModelViewSet):
    queryset = ApiUser.objects.all() # запросом можно смотреть не всех.
    http_method_names = ["post", "path", "get"]
    serializer_class = UserSerializer
    #authentication_classes = []
    #permission_classes = []
    # Разрешаем доступ для всех
    permission_classes = [permissions.AllowAny]


# смотрим склады
class StorageModelViewSet(viewsets.ModelViewSet):
    queryset = Storage.objects.all()
    serializer_class = StorageSerializer
    # Разрешаем доступ только для аутентифицированных юзеров
    permission_classes = [permissions.IsAuthenticated]
    # < -------- нужен ли этот код?
    """
    # показываем только свободные комнаты
    @action(detail=True)
    # endpoint будет называться как напишем после def
    def product(self, request, pk=None):
        storage = get_object_or_404(Storage.objects.all(), id=pk)
        free_products = storage.products.filter(sales__isnull=True)
        return Response(
            ProductSerializer(free_products, many=True).data
        )
    """
# смотрим товар
class ProductModelViewSet(viewsets.ModelViewSet):
    queryset = Product.objects.all()
    serializer_class = ProductSerializer
    # Разрешаем доступ только для аутентифицированных юзеров
    permission_classes = [permissions.IsAuthenticated]


# смотрим закупки
class PurchaseModelViewSet(viewsets.ModelViewSet):
    queryset = Purchase.objects.all()
    serializer_class = PurchaseSerializer
    # Разрешаем доступ только для аутентифицированных юзеров
    permission_classes = [permissions.IsAuthenticated]

    # Меняем метод сохранения объекта
    def perform_create(self, serializer):
        user = self.request.user # Получаем текущего юзера
        # проверяем что он Поставщик
        if user.usertype != "supplier":
            raise permissions.PermissionDenided("Закупка доступна только поставщикам")
        # здесь надо сложить остаток с поставкой
        # надо получить данные по остаткам продукта на
        product = serializer.validated_data["product"]  # Получение товара из валидированных данных
        # Увеличиваем количество товара на складе
        product.quantity += (serializer.validated_data)
        product.save()  # Сохранение обновленного товара

        serializer.save(supplier=user) # сохраняем экземпляр с указанием поставщика


# смотрим продажи
class SaleModelViewSet(viewsets.ModelViewSet):
    queryset = Sale.objects.all()
    serializer_class = SaleSerializer
    # Разрешаем доступ только для аутентифицированных юзеров
    permission_classes = [permissions.IsAuthenticated]

    # Меняем метод сохранения объекта
    def perform_create(self, serializer):
        user = self.request.user # Получаем текущего юзера
        # проверяем что он Поставщик
        if user.usertype != "customer":
            raise permissions.PermissionDenided("Продажа доступна только покупателям")
        product = serializer.validated_data["product"]  # Получение товара из валидированных данных
        # Проверка что хватит остака
        # Если запрашиваемое количество больше остатка
        if serializer.validated_data["quantity"]:
            raise serializer.ValidationError("Количество превышает остаток на складе")
        serializer.save(customer=user)  # Сохранение объекта с указанием покупателя
        # Уменьшаем количество товара на складе
        product.quantity -= (serializer.validated_data)
        product.save()  # Сохранение обновленного товара
