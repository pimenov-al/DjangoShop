from rest_framework import serializers
from rest_framework import validators
from api.models import ApiUser, Storage, Product, Purchase, Sale


# СДЕЛАТЬ - проверить что норм. протяну выбор типа юзера из списка - поставщик, покупатель

class UserSerializer(serializers.Serializer):
    #какие поля хотии отдавать\получать
    # валидатор проверяет уникальность (имя пользователя и почта)
    username = serializers.CharField(max_length=128, validators=[
        validators.UniqueValidator(ApiUser.objects.all())
    ])

    # ПРОВЕРИТЬ - ЧТО норм. протянул тип юзера - поставщик, покупатель
    usertype = serializers.CharField(max_length=20)

    email = serializers.EmailField(validators=[
        validators.UniqueValidator(ApiUser.objects.all())
    ])
    password = serializers.CharField(min_length=6, max_length=20, write_only=True)
    #write_only - чтоб не возвращать пароль юзеру

    # логика обновления юзера: почта и пароль
    # тип Поставщик/Покупатель не даю обновлять
    def update(self, instance, validated_data):
        if email := validated_data.get("email"):
            instance.email = email
            instance.save(update_fields=["email"])

        if password := validated_data.get("password"):
            instance.set_password(password)
            instance.save(update_fields=["password"])
        return instance

    # логика создания юзера
    def create(self, validated_data):
        user = ApiUser.objects.create(
            email=validated_data["email"],
            username=validated_data["username"],
            usertype=validated_data["usertype"],
        )

        user.set_password(validated_data["password"])
        user.save(update_fields=["password"])# для легкости обновления укажем только pswrd
        return user


# сериализаторы для склада, товара, закупки и продажи
class StorageSerializer(serializers.ModelSerializer):
    class Meta:
        model = Storage
        fields = "__all__" #сериализуем все поля
        extra_kwarg = {"id":{"read_only": True}} #кроме id


class ProductSerializer(serializers.ModelSerializer):
    class Meta:
        model = Product
        fields = "__all__" #сериализуем все поля
        extra_kwarg = {"id":{"read_only": True}} #кроме id


class PurchaseSerializer(serializers.ModelSerializer):
    class Meta:
        model = Purchase
        fields = "__all__" #сериализуем все поля
        extra_kwarg = {"id":{"read_only": True}} #кроме id


class SaleSerializer(serializers.ModelSerializer):
    class Meta:
        model = Sale
        fields = "__all__" #сериализуем все поля
        extra_kwarg = {"id":{"read_only": True}} #кроме id
