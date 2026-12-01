from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from .models import Film, Category, Product, Review
from django.db.models import Avg, Count
from django.db.models.functions import Round
from .serializers import (
    FilmDetailSerializer, FilmListSerializer, FilmValidateSerializer,
    CategorySerializer, CategoryDetailSerializer, CategoryValidateSerializer,
    ProductSerializer, ProductDetailSerializer, ProductValidateSerializer,
    ReviewSerializer, ReviewDetailSerializer, ReviewValidateSerializer,
    ProductReviewsSerializer,
)


@api_view(http_method_names=['GET', 'PUT', 'DELETE'])
def film_detail_api(request, id):
    try:
        film = Film.objects.get(id=id)
    except Film.DoesNotExist:
        return Response(status=status.HTTP_404_NOT_FOUND)

    if request.method == 'GET':
        data = FilmDetailSerializer(film, many=False).data
        return Response(data=data)

    elif request.method == 'PUT':
        serializer = FilmValidateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        validated = serializer.validated_data

        film.title = validated['title']
        film.description = validated['description']
        film.rating = validated['rating']
        film.release_year = validated['release_year']
        film.is_hit = validated['is_hit']
        film.director_id = validated['director_id']
        film.save()
        film.genres.set(validated['genres'])

        return Response(data=FilmDetailSerializer(film).data)

    elif request.method == 'DELETE':
        film.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


@api_view(http_method_names=['GET', 'POST'])
def film_list_api(request):
    if request.method == 'GET':
        films = Film.objects.select_related('director').prefetch_related('genres').all()

        data = FilmListSerializer(films, many=True).data

        return Response(data=data)

    elif request.method == 'POST':
        serializer = FilmValidateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        validated = serializer.validated_data

        film = Film.objects.create(
            title=validated['title'],
            description=validated['description'],
            rating=validated['rating'],
            release_year=validated['release_year'],
            is_hit=validated['is_hit'],
            director_id=validated['director_id'],
        )
        film.genres.set(validated['genres'])

        return Response(status=status.HTTP_201_CREATED,
                        data=FilmDetailSerializer(film).data)


@api_view(http_method_names=['GET', 'POST'])
def category_list_api(request):
    if request.method == 'GET':
        categories = Category.objects.annotate(products_count=Count('product'))
        data = CategorySerializer(categories, many=True).data
        return Response(data=data)

    elif request.method == 'POST':
        serializer = CategoryValidateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        category = Category.objects.create(name=serializer.validated_data['name'])

        return Response(status=status.HTTP_201_CREATED,
                        data=CategoryDetailSerializer(category).data)


@api_view(http_method_names=['GET', 'PUT', 'DELETE'])
def category_detail_api(request, id):
    try:
        category = Category.objects.get(id=id)
    except Category.DoesNotExist:
        return Response(status=status.HTTP_404_NOT_FOUND)

    if request.method == 'GET':
        data = CategoryDetailSerializer(category, many=False).data
        return Response(data=data)

    elif request.method == 'PUT':
        serializer = CategoryValidateSerializer(category, data=request.data)
        serializer.is_valid(raise_exception=True)

        category.name = serializer.validated_data['name']
        category.save()

        return Response(data=CategoryDetailSerializer(category).data)

    elif request.method == 'DELETE':
        category.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


@api_view(http_method_names=['GET'])
def product_reviews_api(request):
    products = Product.objects.prefetch_related('reviews').annotate(
        rating=Round(Avg('reviews__stars'), 1)
    )
    data = ProductReviewsSerializer(products, many=True).data
    return Response(data=data)


@api_view(http_method_names=['GET', 'POST'])
def product_list_api(request):
    if request.method == 'GET':
        products = Product.objects.all()
        data = ProductSerializer(products, many=True).data
        return Response(data=data)

    elif request.method == 'POST':
        serializer = ProductValidateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        validated = serializer.validated_data

        product = Product.objects.create(
            title=validated['title'],
            description=validated['description'],
            price=validated['price'],
            category_id=validated['category_id'],
        )

        return Response(status=status.HTTP_201_CREATED,
                        data=ProductDetailSerializer(product).data)


@api_view(http_method_names=['GET', 'PUT', 'DELETE'])
def product_detail_api(request, id):
    try:
        product = Product.objects.get(id=id)
    except Product.DoesNotExist:
        return Response(status=status.HTTP_404_NOT_FOUND)

    if request.method == 'GET':
        data = ProductDetailSerializer(product, many=False).data
        return Response(data=data)

    elif request.method == 'PUT':
        serializer = ProductValidateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        validated = serializer.validated_data

        product.title = validated['title']
        product.description = validated['description']
        product.price = validated['price']
        product.category_id = validated['category_id']
        product.save()

        return Response(data=ProductDetailSerializer(product).data)

    elif request.method == 'DELETE':
        product.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


@api_view(http_method_names=['GET', 'POST'])
def review_list_api(request):
    if request.method == 'GET':
        reviews = Review.objects.all()
        data = ReviewSerializer(reviews, many=True).data
        return Response(data=data)

    elif request.method == 'POST':
        serializer = ReviewValidateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        validated = serializer.validated_data

        review = Review.objects.create(
            text=validated['text'],
            stars=validated['stars'],
            product_id=validated['product_id'],
        )

        return Response(status=status.HTTP_201_CREATED,
                        data=ReviewDetailSerializer(review).data)


@api_view(http_method_names=['GET', 'PUT', 'DELETE'])
def review_detail_api(request, id):
    try:
        review = Review.objects.get(id=id)
    except Review.DoesNotExist:
        return Response(status=status.HTTP_404_NOT_FOUND)

    if request.method == 'GET':
        data = ReviewDetailSerializer(review, many=False).data
        return Response(data=data)

    elif request.method == 'PUT':
        serializer = ReviewValidateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        validated = serializer.validated_data

        review.text = validated['text']
        review.stars = validated['stars']
        review.product_id = validated['product_id']
        review.save()

        return Response(data=ReviewDetailSerializer(review).data)

    elif request.method == 'DELETE':
        review.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)