import { Component, inject, OnInit, OnDestroy } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { ActivatedRoute, Router, RouterLink } from '@angular/router';
import { Subject, takeUntil } from 'rxjs';
import {
  ProductService,
  Product,
  ProductVariant,
} from '../product.service';

@Component({
  selector: 'app-product-detail',
  imports: [CommonModule, FormsModule, RouterLink],
  templateUrl: './product-detail.component.html',
  styleUrl: './product-detail.component.scss',
})
export class ProductDetailComponent implements OnInit, OnDestroy {
  private productService = inject(ProductService);
  private route = inject(ActivatedRoute);
  private router = inject(Router);
  private destroy$ = new Subject<void>();

  productId = '';
  isNew = false;
  loading = false;
  saving = false;

  product: Product = {
    name: '',
    description: '',
    basePrice: 0,
    attributes: {},
  };

  attributesJson = '{}';
  attributesError = '';

  // Variant editing
  showVariantForm = false;
  editingVariant: ProductVariant | null = null;
  variantForm: ProductVariant = {
    sku: '',
    options: {},
    price: null,
    stockQty: null,
    isActive: true,
  };
  variantOptionsJson = '{}';
  variantOptionsError = '';

  ngOnInit() {
    const id = this.route.snapshot.paramMap.get('id');
    if (id === 'new') {
      this.isNew = true;
      return;
    }
    this.productId = id!;
    this.loadProduct();
  }

  ngOnDestroy() {
    this.destroy$.next();
    this.destroy$.complete();
  }

  loadProduct() {
    this.loading = true;
    this.productService.get(this.productId).pipe(takeUntil(this.destroy$)).subscribe({
      next: (product) => {
        this.product = product;
        this.attributesJson = JSON.stringify(product.attributes || {}, null, 2);
        this.loading = false;
      },
      error: () => { this.loading = false; },
    });
  }

  saveProduct() {
    this.saving = true;
    this.attributesError = '';

    try {
      this.product.attributes = this.attributesJson.trim() ? JSON.parse(this.attributesJson) : null;
    } catch {
      this.attributesError = 'Invalid JSON format';
      this.saving = false;
      return;
    }

    const action = this.isNew
      ? this.productService.create(this.product)
      : this.productService.update(this.productId, this.product);

    action.pipe(takeUntil(this.destroy$)).subscribe({
      next: (result) => {
        this.saving = false;
        if (this.isNew) {
          this.router.navigate(['/products', result]);
        } else {
          this.loadProduct();
        }
      },
      error: () => { this.saving = false; },
    });
  }

  deleteProduct() {
    if (!confirm('Delete this product and all its variants?')) return;
    this.productService.delete(this.productId).pipe(takeUntil(this.destroy$)).subscribe({
      next: () => this.router.navigate(['/products']),
    });
  }

  // --- Variant CRUD ---

  openVariantForm(variant?: ProductVariant) {
    this.editingVariant = variant || null;
    this.variantOptionsError = '';
    if (variant) {
      this.variantForm = { ...variant };
      this.variantOptionsJson = JSON.stringify(variant.options, null, 2);
    } else {
      this.variantForm = {
        sku: '',
        options: {},
        price: this.product.basePrice,
        stockQty: 0,
        isActive: true,
      };
      this.variantOptionsJson = '{}';
    }
    this.showVariantForm = true;
  }

  closeVariantForm() {
    this.showVariantForm = false;
    this.editingVariant = null;
  }

  saveVariant() {
    this.variantOptionsError = '';
    try {
      this.variantForm.options = JSON.parse(this.variantOptionsJson);
    } catch {
      this.variantOptionsError = 'Invalid JSON format';
      return;
    }

    if (this.editingVariant) {
      this.productService
        .updateVariant(this.productId, this.editingVariant.id!, this.variantForm)
        .pipe(takeUntil(this.destroy$))
        .subscribe({ next: () => { this.closeVariantForm(); this.loadProduct(); } });
    } else {
      this.productService
        .createVariant(this.productId, this.variantForm)
        .pipe(takeUntil(this.destroy$))
        .subscribe({ next: () => { this.closeVariantForm(); this.loadProduct(); } });
    }
  }

  deleteVariant(variantId: string) {
    if (!confirm('Delete this variant?')) return;
    this.productService
      .deleteVariant(this.productId, variantId)
      .pipe(takeUntil(this.destroy$))
      .subscribe({ next: () => this.loadProduct() });
  }

  getVariantOptionsDisplay(options: Record<string, any>): string {
    return Object.entries(options).map(([k, v]) => `${k}: ${v}`).join(', ');
  }

  getAttributeEntries(attrs: Record<string, any>): Array<{ key: string; value: any }> {
    return Object.entries(attrs || {}).map(([key, value]) => ({ key, value }));
  }

  isAttributeValueArray(value: any): boolean {
    return Array.isArray(value);
  }
}
