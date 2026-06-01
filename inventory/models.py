from django.db import models
    
class Stock(models.Model):
    id = models.AutoField(primary_key=True)
    name = models.CharField(max_length=30, unique=True)
    quantity = models.IntegerField(default=1)
    minimum_quantity = models.IntegerField(default=5, help_text="Alert when stock falls below this level")
    is_deleted = models.BooleanField(default=False)

    def __str__(self):
	    return self.name
    
def is_low_stock(self):
        """Check if stock is below minimum quantity"""
        return self.quantity < self.minimum_quantity