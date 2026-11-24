from django.contrib import admin
from .models import Document, ConnexionHistory

@admin.register(Document)
class DocumentAdmin(admin.ModelAdmin):
    list_display = ('file', 'type_doc', 'date_uploaded')

@admin.register(ConnexionHistory)
class ConnexionHistoryAdmin(admin.ModelAdmin):
    list_display = ('user', 'login_time', 'logout_time', 'session_duration')
