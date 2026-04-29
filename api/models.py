from django.contrib.auth.models import AbstractUser
from django.db import models

# Create your models here.
# класс Юзер
class ApiUser(AbstractUser): #будет создан класс с дефолтными полями
    #заглушка - пока буду просто вводить Поставщик/ Покупатель
    #usertype = models.CharField(max_length=20)
    #тип юзера, нужно только 2 фикс значения: поставщик или покупатель
    # https://external.software/archives/75416
    # https://progler.ru/blog/kak-ispolzovat-django-field-choices
    type_choices = [
        ("supplier", "Поставщик"),
        ("customer", "Покупатель")
    ]
    usertype = models.CharField(max_length=8, choices=type_choices, default='1')


class Storage(models.Model):
    name = models.CharField(max_length=128)

    def __str__(self):
        return f"{self.id}: {self.name}"


class Product(models.Model):
    name = models.CharField(max_length=128)
    # добавил кол-вол товара, => 0
    # здесь кол-во :=  кол-во +/- от поставки/продажи
    quantity = models.PositiveIntegerField(default=0)
    # связь товара со складом через внешний ключ
    storage = models.ForeignKey(
        Storage,
        related_name="products",
        on_delete=models.CASCADE
    )


    def __str__(self):
        return f"{self.storage.name}. Product name: {self.name}"


# Закупка (поставка)
class Purchase(models.Model):
    product = models.ForeignKey(
        Product,
        related_name="purchases",
        on_delete=models.CASCADE
    )
    # закупаем только у поставщика
    user = models.ForeignKey(
        ApiUser,
        related_name="purchases",
        on_delete=models.CASCADE
    )

    # добавил кол-вол товара, => 0
    quantity = models.PositiveIntegerField(default=0)

    """
    def __str__(self):
        #return f"{self.user.username}; {self.room.hotel.name}; {self.room.num}"
        return f"{self.user.type}; {self.product.storage.name}; {self.product.name}"
    """


# Продажа
class Sale(models.Model):
        product = models.ForeignKey(
            Product,
            related_name="sales",
            on_delete=models.CASCADE
        )
        # продаем только покупателю
        user = models.ForeignKey(
            ApiUser,
            related_name="sales",
            on_delete=models.CASCADE
        )

        # добавил кол-вол товара, => 0
        quantity = models.PositiveIntegerField(default=0)
        """
        def __str__(self):
            return f"{self.user.type}; {self.product.storage.name}; {self.product.name}"
        """
