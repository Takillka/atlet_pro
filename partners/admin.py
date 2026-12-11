from django.contrib import admin

from .models import MaterialType, Partner, PartnerProduct, PartnerType, Product, ProductType

admin.site.register([PartnerType, Partner, ProductType, MaterialType, Product, PartnerProduct])
