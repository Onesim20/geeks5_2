from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from .models import Film, Category, Product, Review
from django.db.models import Avg, Count
from django.db.models.functions import Round
from .serializers import FilmDetailSerializer, FilmListSerializer,CategorySerializer,CategoryDetailSerializer,ProductSerializer, ProductDetailSerializer,ReviewSerializer, ReviewDetailSerializer, ProductReviewsSerializer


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
    # step 1: collect films (QuerySet)
    films = Film.objects.select_related('director').prefetch_related('genres').all()

    # step 2: reformat QuerySet to list of dictionaries (Serializer)
    data = FilmListSerializer(films, many=True).data

    # step 3: return response
    return Response(data=data)

@api_view(http_method_names=['GET'])
def category_list_api(request):
    categories = Category.objects.annotate(products_count=Count('product'))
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
def product_reviews_api(request):
    products = Product.objects.prefetch_related('reviews').annotate(
        rating=Round(Avg('reviews__stars'), 1)
    )
    data = ProductReviewsSerializer(products, many=True).data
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





