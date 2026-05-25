from django.urls import reverse_lazy
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView
from .models import Building, Architect, Style
from .forms import BuildingForm

class BuildingListView(ListView):
    model = Building
    template_name = 'architecture_app/building_list.html'
    context_object_name = 'buildings'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['architects'] = Architect.objects.all()[:5]
        context['styles'] = Style.objects.all()
        return context

class BuildingDetailView(DetailView):
    model = Building
    template_name = 'architecture_app/building_detail.html'
    context_object_name = 'building'

class BuildingCreateView(CreateView):
    model = Building
    form_class = BuildingForm
    template_name = 'architecture_app/building_form.html'
    success_url = reverse_lazy('architecture_app:building_list')

class BuildingUpdateView(UpdateView):
    model = Building
    form_class = BuildingForm
    template_name = 'architecture_app/building_form.html'
    success_url = reverse_lazy('architecture_app:building_list')

class BuildingDeleteView(DeleteView):
    model = Building
    template_name = 'architecture_app/building_confirm_delete.html'
    success_url = reverse_lazy('architecture_app:building_list')