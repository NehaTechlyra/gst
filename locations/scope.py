from django.db import models
from django.db.models import Q, Subquery

from Lyraerp.utils.thread_locals import (
    get_current_location, is_company_owner, is_location_scope_active,
)


class LocationQuerySet(models.QuerySet):
    def for_location(self, location):
        return self.filter(location=location)


class LocationManager(models.Manager.from_queryset(LocationQuerySet)):
    """Automatically scope location-owned records for branch users."""

    location_field = "location_id"

    def get_queryset(self):
        queryset = super().get_queryset()
        location = get_current_location()
        if is_location_scope_active() and not is_company_owner():
            if location is None:
                return queryset.none()
            return queryset.filter(**{self.location_field: location})
        return queryset


class LocationScopedModel(models.Model):
    """Abstract base for records that belong to one company location."""

    location = models.ForeignKey(
        "company_settings.Location",
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="%(app_label)s_%(class)s_records",
        db_index=True,
    )

    objects = LocationManager()

    class Meta:
        abstract = True

    def save(self, *args, **kwargs):
        current_location = get_current_location()
        if current_location is not None:
            if not is_company_owner() or self.location_id is None:
                self.location_id = current_location
        return super().save(*args, **kwargs)


def scope_by_creator_location(queryset, request, creator_field='created_by'):
    """Limit legacy, non-location master records to creators in this branch."""
    if not getattr(request, 'user', None) or not request.user.is_authenticated:
        return queryset.none()
    if getattr(request, 'can_access_all_locations', False):
        return queryset

    location_id = getattr(request, 'location_id', None)
    if location_id is None:
        return queryset.none()

    try:
        from user.models import User as CompanyUser

        branch_usernames = CompanyUser._base_manager.using(queryset.db).filter(
            assigned_location_id=location_id
        ).values('usr_name')
        return queryset.filter(
            Q(**{f'{creator_field}__username__in': Subquery(branch_usernames)})
            | Q(**{f'{creator_field}__isnull': True})
        )
    except Exception:
        return queryset.none()

