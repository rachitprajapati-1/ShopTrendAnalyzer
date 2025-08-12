import pickle
from django.shortcuts import render
from .models import Product

def predict_price_change(product_name, rating, current_price):
    try:
        with open('knn_model.pkl', 'rb') as f:
            knn = pickle.load(f)
        with open('knn_scaler.pkl', 'rb') as f:
            scaler = pickle.load(f)
    except Exception:
        # Model files missing or error
        return {
            'product_name': product_name,
            'current_price': current_price,
            'predicted_price': None,
            'change_ratio': None,
            'prediction': 'model_error'
        }

    # Ensure current_price is always a float
    current_price_float = float(current_price)
    feature_scaled = scaler.transform([[rating]])
    predicted_price = float(knn.predict(feature_scaled)[0])
    change_ratio = (predicted_price - current_price_float) / current_price_float

    if change_ratio > 0.02:
        prediction = 'increase'
    elif change_ratio < -0.02:
        prediction = 'decrease'
    else:
        prediction = 'stable'

    return {
        'product_name': product_name,
        'current_price': current_price,
        'predicted_price': round(predicted_price, 2),
        'change_ratio': round(change_ratio, 3),
        'prediction': prediction
    }

def home(request):
    return render(request, 'home.html')

def analyze(request):
    query = request.GET.get('q', '').strip()
    selected_product_name = request.GET.get('selected_product', '').strip()
    context = {}

    # Recommendations regardless
    recommendations = Product.objects.order_by('?')[:8]
    context['recommendations'] = recommendations

    if selected_product_name:
        # User selected a product from matched list -> show prediction
        products = Product.objects.filter(name=selected_product_name)
        if products.exists():
            # Pick one (can be multiple platforms if exists)
            product = products.first()
            result = predict_price_change(product.name, product.rating, product.price)
            if result['prediction'] != 'model_error':
                result['platform'] = product.platform
                context['result'] = result
            else:
                context['model_error'] = True
        else:
            context['not_found'] = True

    elif query:
        # User typed search, show matched products (up to 5)
        matched_products = Product.objects.filter(name__icontains=query)[:5]
        if matched_products:
            context['matched_products'] = matched_products
        else:
            context['not_found'] = True

    return render(request, 'analyze.html', context)


from django.db.models import Q

def smartshop(request):
    # Filter params (strings from GET)
    name = request.GET.get('name', '').strip()
    min_price = request.GET.get('min_price')
    max_price = request.GET.get('max_price')
    min_rating = request.GET.get('min_rating')
    max_rating = request.GET.get('max_rating')

    products = Product.objects.all()

    # Filter by name if provided (case insensitive contains)
    if name:
        products = products.filter(name__icontains=name)

    # Filter by price range (consider product.price between min and max prices)
    # Since we store Amazon and Flipkart separately, we filter products on either platform matching the range

    if min_price:
        try:
            min_p = float(min_price)
            products = products.filter(price__gte=min_p)
        except ValueError:
            pass

    if max_price:
        try:
            max_p = float(max_price)
            products = products.filter(price__lte=max_p)
        except ValueError:
            pass

    # Filter by rating range
    if min_rating:
        try:
            min_r = float(min_rating)
            products = products.filter(rating__gte=min_r)
        except ValueError:
            pass

    if max_rating:
        try:
            max_r = float(max_rating)
            products = products.filter(rating__lte=max_r)
        except ValueError:
            pass

    # Now group products by name and platform like before, but only filtered ones
    products_diff = {}

    for product in products:
        pname = product.name
        platform = product.platform.lower()
        if pname not in products_diff:
            products_diff[pname] = {
                'amazon': None,
                'flipkart': None,
                'price_diff': None,
                'abs_price_diff': None
            }
        products_diff[pname][platform] = {
            'price': product.price,
            'rating': product.rating,
        }

    # Compute price diff as before
    for pname, data in products_diff.items():
        a = data['amazon']
        f = data['flipkart']
        if a and f and a['price'] is not None and f['price'] is not None:
            a_price = float(a['price'])
            f_price = float(f['price'])
            diff = round(a_price - f_price, 2)
            data['price_diff'] = diff
            data['abs_price_diff'] = abs(diff)
        else:
            data['price_diff'] = None
            data['abs_price_diff'] = None

    return render(request, 'smart_shop.html', {
        'products_diff': products_diff,
    })
