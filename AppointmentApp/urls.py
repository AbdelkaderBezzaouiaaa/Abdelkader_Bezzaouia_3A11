from django.urls import path, re_path

from . import views

urlpatterns = [
    re_path(r"^rendez-vous/(?P<status>en-attente|confirme|annule)/$",
            views.rdv_par_statut, name='rdv_par_statut'),
    path('<int:patient_id>/<int:rdv_id>/', views.detail_rdv, name='detail_rdv'),

    # CRUD AppointmentApp (vues génériques)
    path('', views.ListRdv.as_view(), name='list_rdv'),
    path('detail/<int:pk>/', views.RdvDetail.as_view(), name='rdv_detail'),
    path('<int:patient_id>/nouveau/', views.PrendreRdv.as_view(), name='prendre_rdv'),
]
