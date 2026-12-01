from django.contrib import admin

from .models import Learner, Lesson, LessonProgress, Level, Task, TaskProgress


class LessonInline(admin.TabularInline):
    model = Lesson
    extra = 0
    fields = ("order", "title", "slug", "minutes")


@admin.register(Level)
class LevelAdmin(admin.ModelAdmin):
    list_display = ("order", "title", "slug", "icon", "accent")
    list_display_links = ("title",)
    list_editable = ("order",)
    inlines = [LessonInline]


class TaskInline(admin.TabularInline):
    model = Task
    extra = 0
    fields = ("order", "title", "slug", "difficulty")


@admin.register(Lesson)
class LessonAdmin(admin.ModelAdmin):
    list_display = ("title", "level", "order", "minutes")
    list_filter = ("level",)
    search_fields = ("title", "summary")
    inlines = [TaskInline]


@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    list_display = ("title", "lesson", "order", "difficulty")
    list_filter = ("lesson__level", "difficulty")
    search_fields = ("title", "prompt")


@admin.register(Learner)
class LearnerAdmin(admin.ModelAdmin):
    list_display = ("key", "created", "last_seen")
    readonly_fields = ("key", "created", "last_seen")


@admin.register(LessonProgress)
class LessonProgressAdmin(admin.ModelAdmin):
    list_display = ("learner", "lesson", "theory_done", "quiz_correct", "quiz_total", "updated")
    list_filter = ("theory_done",)


@admin.register(TaskProgress)
class TaskProgressAdmin(admin.ModelAdmin):
    list_display = ("learner", "task", "solved", "attempts", "updated")
    list_filter = ("solved",)
