from rest_framework.response import Response
from rest_framework.request import Request
from rest_framework.views import APIView
from rest_framework import status
from rest_framework import viewsets

from django.core.exceptions import ObjectDoesNotExist



"""
APIView
    # CRUD
    READ
    def get(self, request)
    CREATE
    def post(self, request)
    UPDATE
    def put(self, request)
    DELETE
    def delte(self, request)
    Paartion update
    def patch(self, request)

"""
from .serializers import ProductSerializer, ProductModelSerializer, CategorySerializer
from .models import Product, Category

class ProductViewSet(viewsets.ModelViewSet):
    queryset = Product.objects.all()
    serializer_class = ProductModelSerializer

    def get_queryset(self):
        products = super().get_queryset()

        order = self.request.query_params.get("order")

        if order == "asc":
            products = products.order_by("price")

        elif order == "desc":
            products = products.order_by("-price")

        return products
    def list(self, request, *args, **kwargs):
        print(request)
        return super().list(request, *args, **kwargs)

class ProductView(APIView):
    def get(self, request:Request, id):
        try:
            product = Product.objects.get(id=id)
            return Response({
                "status": status.HTTP_200_OK,
                "message":"Ok",
                "data":ProductSerializer(product).data
            }, status.HTTP_200_OK)
        except ObjectDoesNotExist:
            return Response({
                "status":status.HTTP_404_NOT_FOUND,
                "message":"Product not found",
                "data":None
            }, status.HTTP_404_NOT_FOUND)
            
    def put(self, request:Request, id):
        try:
            product = Product.objects.get(id=id)
            ser_prod = ProductSerializer(product, data=request.data)
            if ser_prod.is_valid(raise_exception=True):
                ser_prod.save()
                return Response({
                    'status': status.HTTP_200_OK,
                    "message":"Product successfuly was updated",
                    'data':ser_prod.data
                }, status=status.HTTP_200_OK)
            return Response({
                'status': status.HTTP_400_BAD_REQUEST,
                "message":"Bad Request",
                'data':ser_prod.errors
            }, status.HTTP_400_BAD_REQUEST)
        except ObjectDoesNotExist:
            return Response({
                "status":status.HTTP_404_NOT_FOUND,
                "message":"Product not found",
                "data":None
            }, status.HTTP_404_NOT_FOUND)

class ProductListView(APIView):
    def get(self, request:Request):
        order = request.query_params.get("order", None)
        if order:
            products = Product.objects.all().order_by("price" if 'asc' in order else "-price")
        else: products = Product.objects.all()  
        ser_prod = ProductSerializer(products, many=True)
        return Response(ser_prod.data, status=status.HTTP_200_OK)
    
    def post(self, request:Request):
        serializer = ProductSerializer(data=request.data)
        if serializer.is_valid(raise_exception=True):
            serializer.save()
            return Response({
                'status': status.HTTP_201_CREATED,
                "message":"Product successfuly was created",
                'data':serializer.data
                }, status=status.HTTP_201_CREATED)
        return Response({
            'status': status.HTTP_400_BAD_REQUEST,
            "message":"Bad Request",
            'data':serializer.errors
        }, status.HTTP_400_BAD_REQUEST)

class CategoryAPIView(APIView):
    """
    CRUD для категорій
    GET    /api/categories/          - всі категорії
    POST   /api/categories/          - створити
    GET    /api/categories/<uuid>/   - одна категорія
    PUT    /api/categories/<uuid>/   - оновити
    PATCH  /api/categories/<uuid>/   - часткове оновлення
    DELETE /api/categories/<uuid>/   - видалити
    """

    def get_category(self, pk):
        try:
            return Category.objects.get(pk=pk)
        except ObjectDoesNotExist:
            return None

    def not_found(self):
        return Response({
            "status": status.HTTP_404_NOT_FOUND,
            "message": "Category not found",
            "data": None
        }, status.HTTP_404_NOT_FOUND)

    def get(self, request: Request, pk=None):
        if pk is None:
            categories = Category.objects.all().order_by("name")
            serializer = CategorySerializer(categories, many=True)
            return Response(serializer.data, status=status.HTTP_200_OK)

        category = self.get_category(pk)
        if category is None:
            return self.not_found()
        return Response({
            "status": status.HTTP_200_OK,
            "message": "Ok",
            "data": CategorySerializer(category).data
        }, status.HTTP_200_OK)

    def post(self, request: Request, pk=None):
        serializer = CategorySerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response({
                "status": status.HTTP_201_CREATED,
                "message": "Category successfuly was created",
                "data": serializer.data
            }, status=status.HTTP_201_CREATED)
        return Response({
            "status": status.HTTP_400_BAD_REQUEST,
            "message": "Bad Request",
            "data": serializer.errors
        }, status.HTTP_400_BAD_REQUEST)

    def put(self, request: Request, pk=None, partial=False):
        if pk is None:
            return Response({
                "status": status.HTTP_405_METHOD_NOT_ALLOWED,
                "message": "Id is required",
                "data": None
            }, status.HTTP_405_METHOD_NOT_ALLOWED)

        category = self.get_category(pk)
        if category is None:
            return self.not_found()

        serializer = CategorySerializer(category, data=request.data, partial=partial)
        if serializer.is_valid():
            serializer.save()
            return Response({
                "status": status.HTTP_200_OK,
                "message": "Category successfuly was updated",
                "data": serializer.data
            }, status=status.HTTP_200_OK)
        return Response({
            "status": status.HTTP_400_BAD_REQUEST,
            "message": "Bad Request",
            "data": serializer.errors
        }, status.HTTP_400_BAD_REQUEST)

    def patch(self, request: Request, pk=None):
        return self.put(request, pk, partial=True)

    def delete(self, request: Request, pk=None):
        if pk is None:
            return Response({
                "status": status.HTTP_405_METHOD_NOT_ALLOWED,
                "message": "Id is required",
                "data": None
            }, status.HTTP_405_METHOD_NOT_ALLOWED)

        category = self.get_category(pk)
        if category is None:
            return self.not_found()
        category.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


class ExampleView(APIView):
    
    def get(self, request:Request):
        return Response({"username":"jack_nicolas", "email":"jacknicolas@django.com"},
                            status=status.HTTP_200_OK
                        )
        
    def post(self, request:Request):
        print("headers: ", request.content_type)
        print("POST: ", request.POST)
        print("body: ", request.data)
        r = Response()
        
        data = {
            "status": status.HTTP_200_OK,
            "message": "Ok",
            "data":request.data
        }
        
        r.data = data
        r.headers["Content-Type"]= request.content_type
        if request.data:
            body = request.data
            if body.get('name',None):
                r.headers["name"] = request.data['name']
        r.status_code = status.HTTP_200_OK
        # return Response({'status': status.HTTP_200_OK, 'message':'Ok'})
        return r