from rest_framework.routers import DefaultRouter

from api.views import (UserModelViewSet,
                       SaleModelViewSet,
                       ProductModelViewSet,
                       StorageModelViewSet,
                       PurchaseModelViewSet
                       )


router = DefaultRouter() # заводим роутер
# в нем регаем эндпоинт, связанный с пользователями
# у каждого viewset (для hotel, room, booking) будет свой url
router.register("users", UserModelViewSet)
router.register("storages", StorageModelViewSet)
router.register("product", ProductModelViewSet)
router.register("purchases", PurchaseModelViewSet)
router.register("sales", SaleModelViewSet)

# делаем переменную, которую пока не юзаем,
# а расширим ее и будет юзать ее расширение
urlpatterns = [

]

urlpatterns.extend(router.urls)
