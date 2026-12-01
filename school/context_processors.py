from django.db.models import Prefetch

from .models import Level, Lesson
from .services import find_learner, overall_stats, progress_maps


def school_context(request):
    """Данные для шапки и боковой навигации на всех страницах."""
    levels = list(
        Level.objects.prefetch_related(
            Prefetch("lessons", queryset=Lesson.objects.only("id", "title", "slug", "level_id", "order", "minutes"))
        )
    )
    learner = find_learner(request)
    maps = progress_maps(learner)
    stats = overall_stats(learner)
    return {
        "nav_levels": levels,
        "nav_done": maps["done_lessons"],
        "nav_stats": stats,
    }
