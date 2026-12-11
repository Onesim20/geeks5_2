from django.db.models import Avg, Count
from django.db.models.functions import Round
from rest_framework import status
from rest_framework.generics import ListAPIView, ListCreateAPIView, RetrieveUpdateDestroyAPIView
from rest_framework.pagination import PageNumberPagination
from rest_framework.response import Response
from rest_framework.viewsets import ModelViewSet

from .models import Film, Genre, Director, Category, Product, Review
from .serializers import (
    FilmDetailSerializer, FilmListSerializer, FilmValidateSerializer,
    GenreSerializer, DirectorSerializer, DirectorValidateSerializer,
    CategorySerializer, CategoryDetailSerializer, CategoryValidateSerializer,
    ProductSerializer, ProductDetailSerializer, ProductValidateSerializer,
    ReviewSerializer, ReviewDetailSerializer, ReviewValidateSerializer,
    ProductReviewsSerializer,
)


class TotalPagination(PageNumberPagination):
    page_size = 3

    def get_paginated_response(self, data):
        return Response({
            'total': self.page.paginator.count,
            'next': self.get_next_link(),
            'previous': self.get_previous_link(),
            'results': data,
        })


class GenreListAPIView(ListCreateAPIView):
    queryset = Genre.objects.order_by('id')
    serializer_class = GenreSerializer
    pagination_class = TotalPagination


class GenreDetailAPIView(RetrieveUpdateDestroyAPIView):
    queryset = Genre.objects.all()
    serializer_class = GenreSerializer
    lookup_field = 'id'


class DirectorViewSet(ModelViewSet):
    queryset = Director.objects.order_by('id')
    serializer_class = DirectorSerializer
    pagination_class = TotalPagination
    lookup_field = 'id'

    def get_serializer_class(self):
        if self.request.method in ['POST', 'PUT']:
            return DirectorValidateSerializer
        return self.serializer_class


class CRUDViewSet(ModelViewSet):
    lookup_field = 'id'
    list_serializer_class = None
    detail_serializer_class = None
    validate_serializer_class = None

    def get_serializer_class(self):
        if self.action == 'list':
            return self.list_serializer_class
        if self.action == 'retrieve':
            return self.detail_serializer_class
        return self.validate_serializer_class

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        instance = serializer.save()
        return Response(status=status.HTTP_201_CREATED,
                        data=self.detail_serializer_class(instance).data)

    def update(self, request, *args, **kwargs):
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data)
        serializer.is_valid(raise_exception=True)
        instance = serializer.save()
        return Response(data=self.detail_serializer_class(instance).data)


class FilmViewSet(CRUDViewSet):
    queryset = Film.objects.select_related('director').prefetch_related('genres')
    list_serializer_class = FilmListSerializer
    detail_serializer_class = FilmDetailSerializer
    validate_serializer_class = FilmValidateSerializer


class CategoryViewSet(CRUDViewSet):
    queryset = Category.objects.annotate(products_count=Count('product'))
    list_serializer_class = CategorySerializer
    detail_serializer_class = CategoryDetailSerializer
    validate_serializer_class = CategoryValidateSerializer


class ProductViewSet(CRUDViewSet):
    queryset = Product.objects.all()
    list_serializer_class = ProductSerializer
    detail_serializer_class = ProductDetailSerializer
    validate_serializer_class = ProductValidateSerializer


class ReviewViewSet(CRUDViewSet):
    queryset = Review.objects.all()
    list_serializer_class = ReviewSerializer
    detail_serializer_class = ReviewDetailSerializer
    validate_serializer_class = ReviewValidateSerializer


class ProductReviewsAPIView(ListAPIView):
    queryset = Product.objects.prefetch_related('reviews').annotate(
        rating=Round(Avg('reviews__stars'), 1)
    )
    serializer_class = ProductReviewsSerializer