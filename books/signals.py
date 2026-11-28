from django.db.models.signals import pre_save, post_save, pre_delete, post_delete, m2m_changed
from django.dispatch import receiver

from books.models import Book, SignalLog, Category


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


@receiver(post_save, sender=Book, dispatch_uid="books_book_post_save",)
def book_post_save_handler(sender, instance, created, using, raw, **kwargs):
    if raw:
        return

    if created:
        print("Using : ", using)

        SignalLog.objects.using(using).create(
            signal_name='post_save',
            model_name='Book',
            object_id=str(instance.pk),
            action='created',
            description=f'Book "{instance.title}" was created.',
        )

        print(f'Post Save : Book Created - {instance.title}')

    else:
        changes = []

        old_status = getattr(instance, "_old_status", None)
        old_title = getattr(instance, "_old_title", None)
        old_price = getattr(instance, "_old_price", None)

        if old_status is not None and old_status != instance.status:
            changes.append(f"Status: {old_status} -> {instance.status}")

        if old_title is not None and old_title != instance.title:
            changes.append(f"Title: {old_title} -> {instance.title}")

        if old_price is not None and old_price != instance.price:
            changes.append(f"Price: {old_price} -> {instance.price}")

        description = (
            "; ".join(changes)
            if changes
            else "Book saved without tracked field changes."
        )

        print("Using : ", using)

        SignalLog.objects.using(using).create(
            signal_name="post_save",
            model_name="Book",
            object_id=str(instance.pk),
            action="updated",
            description=description,
        )

        print(f"POST_SAVE: Book Updated - {instance.title}")


@receiver(pre_delete, sender=Book, dispatch_uid='books_book_pre_delete')
def book_pre_delete_handler(sender, instance, using, origin, **kwargs):
    description = (
        f'Deleting Book : '
        f'Title={instance.title}, '
        f'Price={instance.price}, '
        f'Status={instance.status}'
    )

    print("Using : ", using)

    SignalLog.objects.using(using).create(
        signal_name="pre_delete",
        model_name="Book",
        object_id=str(instance.pk),
        action="deleting",
        description=description,
    )

    print(f"PRE_DELETE: Book Will be Delete - {instance.title}")


@receiver(post_delete, sender=Book, dispatch_uid='books_book_post_delete')
def book_post_delete_handler(sender, instance, using, origin, **kwargs):
    
    print("Using : ", using)
    
    SignalLog.objects.using(using).create(
        signal_name='post_delete',
        model_name="Book",
        object_id=str(instance.pk),
        action="deleted",
        description=f'Book "{instance.title}" was deleted.',
    )

    print(f'POST_DELETE: {instance.title}')


@receiver(m2m_changed, sender=Book.categories.through, dispatch_uid='books_book_categories_changed')
def book_categories_changed_handler(sender, instance, action, reverse, model, pk_set, using, **kwargs):

    if action not in {'pre_add', 'post_add', 'pre_remove', 'post_remove', 'pre_clear', 'post_clear'}:
      return

    if reverse:
        object_name = f'Category: {instance.name}'
        related_model_name = 'Book'
    else:
        object_name = f'Book: {instance.title}'
        related_model_name = 'Category'

    if pk_set is not None:
        related_ids = sorted(pk_set)
        related_ids_text = ', '.join(
            str(pk) for pk in related_ids
        )
    else:
        related_ids_text = 'No Id Exist'

    description = (
        f'{object_name} |'
        f'Related Model: {related_model_name} | '
        f'Action: {action} | '
        f'Related IDs: {related_ids_text} | '
        f'Reverse: {reverse} | '
    )
    
    print("Using : ", using)
    
    SignalLog.objects.using(using).create(
        signal_name="m2m_change",
        model_name=instance.__class__.__name__,
        object_id=str(instance.pk),
        action=action,
        description=description,
    )

    print(f'M2M_CHANGE: {description}')

