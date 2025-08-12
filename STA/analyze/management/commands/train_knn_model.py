# management/commands/train_knn_model.py
import pandas as pd
from django.core.management.base import BaseCommand
from analyze.models import Product
from sklearn.neighbors import KNeighborsRegressor
from sklearn.preprocessing import StandardScaler
import pickle

class Command(BaseCommand):
    help = "Train KNN model to predict price from rating and save model/scaler"

    def handle(self, *args, **kwargs):
        qs = Product.objects.all().values('rating', 'price', 'name')
        df = pd.DataFrame(list(qs))
        if len(df) < 3:
            print("Need at least 3 products to train KNN properly.")
            return

        scaler = StandardScaler()
        features_scaled = scaler.fit_transform(df[['rating']])

        knn = KNeighborsRegressor(n_neighbors=3)
        knn.fit(features_scaled, df['price'])

        with open('knn_model.pkl', 'wb') as f:
            pickle.dump(knn, f)
        with open('knn_scaler.pkl', 'wb') as f:
            pickle.dump(scaler, f)

        print("Model and scaler saved.")
