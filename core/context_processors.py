def global_context(request):
    """Add global context for sidebar navigation."""
    context = {
        'current_restaurant': None,
    }
    
    if request.user.is_authenticated:
        # Get current restaurant from session or first available
        restaurant_id = request.session.get('current_restaurant_id')
        
        if restaurant_id:
            from restaurants.models import Restaurant
            try:
                if request.user.is_super_admin:
                    context['current_restaurant'] = Restaurant.objects.get(id=restaurant_id)
                elif request.user.is_owner:
                    context['current_restaurant'] = Restaurant.objects.get(id=restaurant_id, owner=request.user)
                else:
                    # Staff - get from employee profile
                    if hasattr(request.user, 'employee_profile'):
                        emp_restaurant = request.user.employee_profile.restaurant
                        if emp_restaurant.id == int(restaurant_id):
                            context['current_restaurant'] = emp_restaurant
            except:
                pass
        
        # Get all accessible restaurants for switching
        from restaurants.models import Restaurant
        if request.user.is_super_admin:
            context['accessible_restaurants'] = Restaurant.objects.filter(is_active=True)
        elif request.user.is_owner:
            context['accessible_restaurants'] = Restaurant.objects.filter(owner=request.user, is_active=True)
        elif hasattr(request.user, 'employee_profile'):
            context['accessible_restaurants'] = [request.user.employee_profile.restaurant]
        else:
            context['accessible_restaurants'] = []
    
    return context
