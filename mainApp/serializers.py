from rest_framework import serializers
from .models import State, City, Service, Contractor, Lead, Blog, Contact

class StateSerializer(serializers.ModelSerializer):
    class Meta:
        model = State
        fields = ['id', 'name', 'slug']

class CitySerializer(serializers.ModelSerializer):
    state_name = serializers.CharField(source='state.name', read_only=True)
    
    class Meta:
        model = City
        fields = ['id', 'state', 'state_name', 'name', 'slug', 'highlight', 'rating', 'review_count']

class ServiceSerializer(serializers.ModelSerializer):
    class Meta:
        model = Service
        fields = ['id', 'name', 'slug', 'image', 'pic1', 'pic2', 'pic3', 'heading', 'description']

class ContractorListSerializer(serializers.ModelSerializer):
    city_name = serializers.CharField(source='city.name', read_only=True)
    services = ServiceSerializer(many=True, read_only=True)
    
    class Meta:
        model = Contractor
        fields = ['id', 'name', 'image1', 'city', 'city_name', 'services', 'rating', 'reviews_count', 'experience_years', 'verified', 'featured']

class ContractorDetailSerializer(serializers.ModelSerializer):
    city_name = serializers.CharField(source='city.name', read_only=True)
    state_name = serializers.CharField(source='city.state.name', read_only=True)
    services = ServiceSerializer(many=True, read_only=True)
    
    class Meta:
        model = Contractor
        fields = ['id', 'name', 'phone', 'email', 'image1', 'image2', 'image3', 'image4', 'image5', 
                  'city', 'city_name', 'state_name', 'services', 'address', 'experience_years', 
                  'aboutus', 'website', 'verified', 'featured', 'rating', 'reviews_count', 'created_at']

class LeadSerializer(serializers.ModelSerializer):
    class Meta:
        model = Lead
        fields = ['id', 'name', 'phone', 'city', 'service', 'message', 'assigned_to', 'created_at', 'status']
        read_only_fields = ['id', 'created_at', 'assigned_to']

class BlogSerializer(serializers.ModelSerializer):
    class Meta:
        model = Blog
        fields = ['id', 'title', 'slug', 'image', 'heading', 'description', 'created_at', 'status']

class ContactSerializer(serializers.ModelSerializer):
    class Meta:
        model = Contact
        fields = ['id', 'name', 'phone', 'subject', 'message', 'date', 'status']
        read_only_fields = ['id', 'date']
