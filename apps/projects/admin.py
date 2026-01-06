from django.contrib import admin
from .models import Project, ProjectMember, Board


class ProjectMemberInline(admin.TabularInline):
    model = ProjectMember
    extra = 1


class BoardInline(admin.TabularInline):
    model = Board
    extra = 0


@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = ('name', 'owner', 'created_at', 'member_count')
    list_filter = ('created_at',)
    search_fields = ('name', 'description', 'owner__email')
    inlines = [ProjectMemberInline, BoardInline]
    
    def member_count(self, obj):
        return obj.members.count()
    member_count.short_description = 'Membres'


@admin.register(Board)
class BoardAdmin(admin.ModelAdmin):
    list_display = ('name', 'project', 'created_at')
    list_filter = ('project', 'created_at')
    search_fields = ('name', 'project__name')
