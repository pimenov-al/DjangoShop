from django.shortcuts import render
from django.contrib.admin import action
from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.generics import get_object_or_404
from rest_framework.response import Response

from api.models import ApiUser, Purchase, Sale, Storage, Product
from api.serializers import UserSerializer, PurchaseSerializer, SaleSerializer, StorageSerializer, ProductSerializer


# Create your views here.

# смотрим юзеров
class UserModelViewSet(viewsets.ModelViewSet):
    queryset = ApiUser.objects.all() # запросом можно смотреть не всех.
    http_method_names = ["post", "path", "get"]
    serializer_class = UserSerializer

    authentication_classes = []
    permission_classes = []


# смотрим склады
class StorageModelViewSet(viewsets.ModelViewSet):
    queryset = Storage.objects.all()
    serializer_class = StorageSerializer

    # показываем только свободные комнаты
    @action(detail=True)
    # endpoint будет называться как напишем после def
    def product(self, request, pk=None):
        storage = get_object_or_404(Storage.objects.all(), id=pk)
        free_products = storage.products.filter(sales__isnull=True)
        return Response(
            ProductSerializer(free_products, many=True).data
        )

# смотрим товар, только доступный к продаже/т.е. остатки
class ProductModelViewSet(viewsets.ModelViewSet):
    queryset = Product.objects.all()
    serializer_class = ProductSerializer
"""
Этот код д.б. здесь или на складе?

>>>>>>>>>>>>>>>>>>> я здесь    

    # показываем только свободные комнаты
    @action(detail=True)
    # endpoint будет называться как напишем после def
    def rooms(self, request, pk=None):
        hotel = get_object_or_404(Hotel.objects.all(), id=pk)
        free_rooms = hotel.rooms.filter(bookings__isnull=True)
        return Response(
            RoomSerializer(free_rooms, many=True).data
        )
"""

# смотрим закупки
class PurchaseModelViewSet(viewsets.ModelViewSet):
    queryset = Purchase.objects.all()
    serializer_class = PurchaseSerializer


# смотрим продажи
class SaleModelViewSet(viewsets.ModelViewSet):
    queryset = Sale.objects.all()
    serializer_class = SaleSerializer