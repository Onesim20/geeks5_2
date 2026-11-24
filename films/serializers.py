from rest_framework import serializers
from .models import Film, Category, Product, Review


class FilmDetailSerializer(serializers.ModelSerializer):
    class Meta:
        model = Film
        # fields = ['id', 'title', 'description', 'rating', 'release_year', 'is_hit']
        fields = '__all__'
        # exclude = ['created', 'updated']
        # fields = 'id title description rating release_year is_hit'.split()


class FilmListSerializer(serializers.ModelSerializer):
    class Meta:
        model = Film
        fields = 'id title description rating release_year is_hit'.split()


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = '__all__'

class CategoryDetailSerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = '__all__'

class ProductSerializer(serializers.ModelSerializer):
    class Meta:
        model = Product
        fields = '__all__'

class ProductDetailSerializer(serializers.ModelSerializer):
    class Meta:
        model = Product
        fields = '__all__'

class ReviewSerializer(serializers.ModelSerializer):
    class Meta:
        model = Review
        fields = '__all__'

class ReviewDetailSerializer(serializers.ModelSerializer):
    class Meta:
        model = Review
        fields = '__all__'