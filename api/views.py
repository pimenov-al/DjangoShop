from http.client import responses

from django.contrib.auth.decorators import permission_required
from django.shortcuts import render
from django.contrib.admin import action
from rest_framework import viewsets, permissions
from rest_framework.decorators import action
from rest_framework.generics import get_object_or_404
from rest_framework.response import Response

from django.contrib.auth.models import AbstractUser
from django.db import models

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


# смотрим юзеров
class UserModelViewSet(viewsets.ModelViewSet):
    queryset = ApiUser.objects.all() # запросом можно смотреть не всех.
    http_method_names = ["post", "path", "get"]
    serializer_class = UserSerializer
    #authentication_classes = []
    #permission_classes = []
    # Разрешаем доступ для всех
#    permission_classes = [permissions.AllowAny]


# смотрим склады
class StorageModelViewSet(viewsets.ModelViewSet):
    queryset = Storage.objects.all()
    serializer_class = StorageSerializer
    # СМОТРЯТ ВСЕ

    """                                          < -------- нужен ли этот код?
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
    # СМОТРЯТ ВСЕ


# смотрим закупки
class PurchaseModelViewSet(viewsets.ModelViewSet):
    queryset = Purchase.objects.all()
    serializer_class = PurchaseSerializer
    # Разрешаем доступ только для аутентифицированных юзеров - OK
    permission_classes = [permissions.IsAuthenticated]
    # Меняем метод сохранения объекта
    def perform_create(self, serializer):
        user = self.request.user # Получаем текущего юзера
        # проверяем что он Поставщик------------- OK
        Response({'usertype': user.usertype})
        if user.usertype != "Поставщик":
            raise ValueError("Закупка доступна только поставщикам")
        # Получение товара из валидированных данных
        product = serializer.validated_data["product"]
        # Увеличиваем количество товара на складе ------------- OK
        product.quantity += serializer.validated_data["quantity"]
        product.save()  # Сохранение обновленного товара
        # сохраняем экземпляр с указанием поставщика
        serializer.save()

# смотрим продажи
class SaleModelViewSet(viewsets.ModelViewSet):
    queryset = Sale.objects.all()
    serializer_class = SaleSerializer
    # Разрешаем доступ только для аутентифицированных юзеров - OK
    permission_classes = [permissions.IsAuthenticated]
    # Меняем метод сохранения объекта
    def perform_create(self, serializer):
        user = self.request.user # Получаем текущего юзера
        # проверяем что он Покупатель ------------- OK
        Response({'usertype': user.usertype})
        if user.usertype != "Покупатель":
            raise ValueError("Покупка доступна только покупателям")
        # Получение товара из валидированных данных
        product = serializer.validated_data["product"]
        # Проверяем что объем покупки не превышает остаток на складе
        product_amount = product.quantity
        sale_amount = serializer.validated_data["quantity"]
        if sale_amount > product_amount:
            raise ValueError("Количество превышает остаток на складе")
        # Если проверка ок - уменьшаем количество товара на складе - OK
        product.quantity -= serializer.validated_data["quantity"]
        product.save()  # Сохранение обновленного товара
        # Сохранение объекта с указанием покупателя
#        serializer.save(customer=user) #если так - Sale() got unexpected arg "customer"
        # Сохранение объекта
        serializer.save()
