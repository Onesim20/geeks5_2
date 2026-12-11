from datetime import date
from decimal import Decimal

from django.db import transaction
from rest_framework import serializers
from rest_framework.exceptions import ValidationError
from .models import Film, Director, Genre, Category, Product, Review


class GenreSerializer(serializers.ModelSerializer):
    class Meta:
        model = Genre
        fields = '__all__'


class DirectorSerializer(serializers.ModelSerializer):
    class Meta:
        model = Director
        fields = 'id first_name last_name'.split()


class DirectorValidateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Director
        fields = 'id first_name last_name birthday'.split()

    def validate_birthday(self, birthday):
        if birthday > date.today():
            raise ValidationError('Birthday cannot be in the future')
        return birthday


class FilmDetailSerializer(serializers.ModelSerializer):
    class Meta:
        model = Film
        fields = '__all__'


class FilmListSerializer(serializers.ModelSerializer):
    director = DirectorSerializer(many=False)
    genres = serializers.SerializerMethodField()

    class Meta:
        model = Film
        fields = 'id title description rating release_year is_hit director genres'.split()

    def get_genres(self, film):
        return film.genre_names()


class CategorySerializer(serializers.ModelSerializer):
    products_count = serializers.IntegerField(read_only=True)

    class Meta:
        model = Category
        fields = 'id name products_count'.split()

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


class ReviewShortSerializer(serializers.ModelSerializer):
    class Meta:
        model = Review
        fields = 'id text stars'.split()


class ProductReviewsSerializer(serializers.ModelSerializer):
    reviews = ReviewShortSerializer(many=True, read_only=True)
    rating = serializers.FloatField(read_only=True)

    class Meta:
        model = Product
        fields = 'id title description price category reviews rating'.split()


def contains_letter(value):
    return any(char.isalpha() for char in value)


def same_text(first, second):
    return first.strip().casefold() == second.strip().casefold()


class FilmValidateSerializer(serializers.Serializer):
    title = serializers.CharField(max_length=255)
    description = serializers.CharField()
    rating = serializers.DecimalField(max_digits=3, decimal_places=1,
                                      min_value=1, max_value=10)
    release_year = serializers.IntegerField()
    is_hit = serializers.BooleanField(default=True)
    director_id = serializers.IntegerField()
    genres = serializers.ListField(child=serializers.IntegerField(),
                                   allow_empty=False)

    def validate_release_year(self, release_year):
        current_year = date.today().year
        if not 1888 <= release_year <= current_year:
            raise ValidationError(
                f'release_year must be between 1888 and {current_year}')
        return release_year

    def validate_director_id(self, director_id):
        if not Director.objects.filter(id=director_id).exists():
            raise ValidationError('Director does not exist!')
        return director_id

    def validate_genres(self, genres):
        genres = list(set(genres))
        existing = set(Genre.objects.filter(id__in=genres).values_list('id', flat=True))
        missing = sorted(set(genres) - existing)
        if missing:
            raise ValidationError(f'Genres do not exist: {missing}')
        return genres

    def create(self, validated_data):
        genres = validated_data.pop('genres')
        with transaction.atomic():
            film = Film.objects.create(**validated_data)
            film.genres.set(genres)
        return film

    def update(self, film, validated_data):
        genres = validated_data.pop('genres')
        with transaction.atomic():
            for field, value in validated_data.items():
                setattr(film, field, value)
            film.save()
            film.genres.set(genres)
        return film


class CategoryValidateSerializer(serializers.Serializer):
    name = serializers.CharField(min_length=2, max_length=100)

    def validate_name(self, name):
        if not contains_letter(name):
            raise ValidationError('Name must contain at least one letter')
        categories = Category.objects.all()
        if self.instance:
            categories = categories.exclude(id=self.instance.id)
        if any(same_text(category.name, name) for category in categories):
            raise ValidationError('Category with this name already exists')
        return name

    def create(self, validated_data):
        return Category.objects.create(**validated_data)

    def update(self, category, validated_data):
        category.name = validated_data['name']
        category.save()
        return category


class ProductValidateSerializer(serializers.Serializer):
    title = serializers.CharField(min_length=2, max_length=100)
    description = serializers.CharField()
    price = serializers.DecimalField(max_digits=10, decimal_places=2,
                                     min_value=Decimal('0.01'))
    category_id = serializers.IntegerField()

    def validate_title(self, title):
        if not contains_letter(title):
            raise ValidationError('Title must contain at least one letter')
        return title

    def validate_category_id(self, category_id):
        if not Category.objects.filter(id=category_id).exists():
            raise ValidationError('Category does not exist!')
        return category_id

    def validate(self, attrs):
        products = Product.objects.filter(category_id=attrs['category_id'])
        if self.instance:
            products = products.exclude(id=self.instance.id)
        if any(same_text(product.title, attrs['title']) for product in products):
            raise ValidationError(
                {'title': 'Product with this title already exists in this category'})
        return attrs

    def create(self, validated_data):
        return Product.objects.create(**validated_data)

    def update(self, product, validated_data):
        for field, value in validated_data.items():
            setattr(product, field, value)
        product.save()
        return product


class ReviewValidateSerializer(serializers.Serializer):
    text = serializers.CharField(min_length=3, max_length=1000)
    stars = serializers.IntegerField(min_value=1, max_value=5, default=5)
    product_id = serializers.IntegerField()

    def validate_text(self, text):
        if not contains_letter(text):
            raise ValidationError('Text must contain at least one letter')
        return text

    def validate_product_id(self, product_id):
        if not Product.objects.filter(id=product_id).exists():
            raise ValidationError('Product does not exist!')
        return product_id

    def create(self, validated_data):
        return Review.objects.create(**validated_data)

    def update(self, review, validated_data):
        for field, value in validated_data.items():
            setattr(review, field, value)
        review.save()
        return review