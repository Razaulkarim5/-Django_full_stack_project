from django.apps import AppConfig

class PerformanceAppConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'performance_app'  # ✅ Must match folder name

    def ready(self):
        import performance_app.signals  # ✅ match your actual app name
