from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('employee.urls')),
    path('accounts/', include('django.contrib.auth.urls')),  # login/logout
]

# static serving in DEBUG (no photos for now but good practice)
if settings.DEBUG:
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
