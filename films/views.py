from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from .models import Film, Category, Product, Review
from django.forms import model_to_dict
from .serializers import FilmDetailSerializer, FilmListSerializer,CategorySerializer,CategoryDetailSerializer,ProductSerializer, ProductDetailSerializer,ReviewSerializer, ReviewDetailSerializer


@api_view(http_method_names=['GET'])
def film_detail_api(request, id):
    try:
        films = Film.objects.get(id=id)
    except Film.DoesNotExist:
        return Response(status=status.HTTP_404_NOT_FOUND)
    data = FilmDetailSerializer(films, many=False).data
    return Response(data=data)

@api_view(http_method_names=['GET'])
def film_list_api(request):
    films = Film.objects.all()
    data = FilmListSerializer(films, many=True).data
    return Response(
        data=data
        )   

@api_view(http_method_names=['GET'])
def category_list_api(request):
    categories = Category.objects.all()
    data = CategorySerializer(categories, many=True).data
    return Response(data=data)

@api_view(http_method_names=['GET'])
def category_detail_api(request, id):
    try:
        category = Category.objects.get(id=id)
    except Category.DoesNotExist:
        return Response(status=status.HTTP_404_NOT_FOUND)
    data = CategoryDetailSerializer(category, many=False).data
    return Response(data=data)


@api_view(http_method_names=['GET'])
def product_list_api(request):
    products = Product.objects.all()
    data = ProductSerializer(products, many=True).data
    return Response(data=data)


@api_view(http_method_names=['GET'])
def product_detail_api(request, id):
    try:
        product = Product.objects.get(id=id)
    except Product.DoesNotExist:
        return Response(status=status.HTTP_404_NOT_FOUND)
    data = ProductDetailSerializer(product, many=False).data
    return Response(data=data)


@api_view(http_method_names=['GET'])
def review_list_api(request):
    reviews = Review.objects.all()
    data = ReviewSerializer(reviews, many=True).data
    return Response(data=data)


@api_view(http_method_names=['GET'])
def review_detail_api(request, id):
    try:
        review = Review.objects.get(id=id)
    except Review.DoesNotExist:
        return Response(status=status.HTTP_404_NOT_FOUND)
    data = ReviewDetailSerializer(review, many=False).data
    return Response(data=data)





