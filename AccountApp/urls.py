from django.urls import path

from . import views

urlpatterns = [
    path('', views.accueil, name='accueil'),
    path('bonjour/<str:classe>/', views.bonjour, name='bonjour'),

    # Médecins (IV : vue fonction, V : ListView)
    path('medecins/fbv/', views.list_medecin, name='list_medecin_fbv'),
    path('medecins/', views.ListMedecin.as_view(), name='list_medecin'),
    path('medecins/<int:doctor_id>/', views.detail_medecin, name='detail_medecin'),

    # Patients et leurs rendez-vous (CRUD)
    path('patients/', views.ListPatient.as_view(), name='list_patient'),
    path('patients/<int:patient_id>/rdv/', views.mes_rdv, name='mes_rdv'),
    path('patients/<int:patient_id>/rdv/<int:pk>/modifier/', views.UpdateRdv.as_view(), name='update_rdv'),
    path('patients/<int:patient_id>/rdv/<int:pk>/annuler/', views.annuler_rdv, name='annuler_rdv'),
    path('patients/<int:patient_id>/rdv/<int:pk>/supprimer/', views.DeleteRdv.as_view(), name='delete_rdv'),
]
