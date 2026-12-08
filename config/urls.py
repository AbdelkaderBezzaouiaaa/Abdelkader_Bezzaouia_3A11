from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path

admin.site.site_header = 'Cabinet Médical — Administration'
admin.site.site_title = 'Cabinet Médical'
admin.site.index_title = 'Tableau de bord'

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('AccountApp.urls')),
    path('rdv/', include('AppointmentApp.urls')),
    path('catalog/', include('catalog.urls')),
]

# Servir les fichiers uploadés (ordonnances PDF) en développement
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
