from django.shortcuts import render

def simple_mvp(request):
    """Simple MVP home page for gold price prediction"""
    prediction = None
    
    if request.method == 'POST':
        try:
            # Get form data
            spx = float(request.POST.get('spx', 4500))
            usd = float(request.POST.get('usd', 1.0))
            gbp = float(request.POST.get('gbp', 0.75))
            silver = float(request.POST.get('silver', 25.5))
            
            # Simple prediction algorithm
            base_price = 1800
            spx_effect = (spx - 4000) * 0.1
            usd_effect = (1 - usd) * 100
            silver_effect = silver * 30
            gbp_effect = (1 - gbp) * 50
            
            prediction = base_price + spx_effect + usd_effect + silver_effect + gbp_effect
            prediction = round(prediction, 2)
            
            context = {
                'prediction': prediction,
                'inputs': {
                    'spx': spx,
                    'usd': usd,
                    'gbp': gbp,
                    'silver': silver
                }
            }
            
        except ValueError:
            context = {'error': 'Please enter valid numbers'}
        return render(request, 'simple_mvp.html', context)
    
    return render(request, 'simple_mvp.html')