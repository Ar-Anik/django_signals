from django.db.models.signals import pre_save
from django.dispatch import receiver

from books.models import Book


@receiver(pre_save, sender=Book, dispatch_uid="books_book_pre_save",)
def book_pre_save_handler(sender, instance, using, raw, **kwargs):

    if raw:
        return

    if instance.pk:
        old_book = (
            sender.objects
            .using(using)
            .filter(pk=instance.pk)
            .values("title", "status", "price")
            .first()
        )

        if old_book:
            instance._old_title = old_book["title"]
            instance._old_status = old_book["status"]
            instance._old_price = old_book["price"]

        else:
            instance._old_title = None
            instance._old_status = None
            instance._old_price = None

    else:
        instance._old_title = None
        instance._old_status = None
        instance._old_price = None


