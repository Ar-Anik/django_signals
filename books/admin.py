from django.contrib import admin
from books.models import Author, Category, Book, SignalLog

@admin.register(Author)
class AuthorAdmin(admin.ModelAdmin):

    list_display = ('id', 'name', 'email')

    search_fields = ('name', 'email', )


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):

    list_display = ('id', 'name', )

    search_fields = ('name', )


@admin.register(Book)
class BookAdmin(admin.ModelAdmin):

    list_display = ('id', 'title', 'author', 'price', 'status', 'created_at', 'updated_at',)

    list_filter = ('status', 'author', 'categories', )

    search_fields = ('title', 'author__name', )

    filter_horizontal = ('categories', )


@admin.register(SignalLog)
class SignalLogAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "signal_name",
        "model_name",
        "object_id",
        "action",
        "created_at",
    )

    list_filter = (
        "signal_name",
        "model_name",
        "action",
    )

    search_fields = (
        "description",
        "object_id",
    )

    readonly_fields = (
        "signal_name",
        "model_name",
        "object_id",
        "action",
        "description",
        "created_at",
    )

