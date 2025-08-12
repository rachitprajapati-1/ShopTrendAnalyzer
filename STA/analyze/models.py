from django.db import models

# Create your models here.
from django.db import models

class Product(models.Model):
    PLATFORM_CHOICES = [
        ('amazon', 'Amazon'),
        ('flipkart', 'Flipkart'),
    ]
    
    name = models.CharField(max_length=255)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    rating = models.FloatField()
    platform = models.CharField(max_length=20, choices=PLATFORM_CHOICES)

    def __str__(self):
        return f"{self.name} ({self.platform}) - ₹{self.price}"
