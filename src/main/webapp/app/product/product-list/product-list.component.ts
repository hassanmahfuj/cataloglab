import { Component, inject, OnInit, OnDestroy } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { RouterLink } from '@angular/router';
import { Subject, debounceTime, distinctUntilChanged, takeUntil } from 'rxjs';
import { ProductService, Product, ProductVariant, ProductFilters, Page } from '../product.service';

@Component({
  selector: 'app-product-list',
  imports: [CommonModule, FormsModule, RouterLink],
  templateUrl: './product-list.component.html',
  styleUrl: './product-list.component.scss',
})
export class ProductListComponent implements OnInit, OnDestroy {
  private productService = inject(ProductService);
  private destroy$ = new Subject<void>();
  private searchSubject = new Subject<string>();

  products: Product[] = [];
  totalElements = 0;
  totalPages = 0;
  currentPage = 0;
  pageSize = 20;

  searchQuery = '';
  minPrice: number | null = null;
  maxPrice: number | null = null;
  sortBy = 'createdAt';
  sortDir = 'desc';

  sidebarOpen = true;
  loading = false;
  deleting = false;

  sortOptions = [
    { label: 'Newest First', value: 'createdAt', dir: 'desc' },
    { label: 'Oldest First', value: 'createdAt', dir: 'asc' },
    { label: 'Price: Low to High', value: 'basePrice', dir: 'asc' },
    { label: 'Price: High to Low', value: 'basePrice', dir: 'desc' },
    { label: 'Name A-Z', value: 'name', dir: 'asc' },
    { label: 'Name Z-A', value: 'name', dir: 'desc' },
  ];

  selectedSortIndex = 0;

  ngOnInit() {
    this.searchSubject
      .pipe(debounceTime(300), distinctUntilChanged(), takeUntil(this.destroy$))
      .subscribe(() => this.loadProducts());

    this.loadProducts();
  }

  ngOnDestroy() {
    this.destroy$.next();
    this.destroy$.complete();
  }

  onSearchInput() {
    this.searchSubject.next(this.searchQuery);
  }

  onSortChange(index: number) {
    this.selectedSortIndex = index;
    const opt = this.sortOptions[index];
    this.sortBy = opt.value;
    this.sortDir = opt.dir;
    this.currentPage = 0;
    this.loadProducts();
  }

  applyFilters() {
    this.currentPage = 0;
    this.loadProducts();
  }

  clearFilters() {
    this.searchQuery = '';
    this.minPrice = null;
    this.maxPrice = null;
    this.selectedSortIndex = 0;
    this.sortBy = 'createdAt';
    this.sortDir = 'desc';
    this.currentPage = 0;
    this.loadProducts();
  }

  goToPage(page: number) {
    if (page < 0 || page >= this.totalPages) return;
    this.currentPage = page;
    this.loadProducts();
  }

  getPageNumbers(): number[] {
    const pages: number[] = [];
    const start = Math.max(0, this.currentPage - 2);
    const end = Math.min(this.totalPages - 1, this.currentPage + 2);
    for (let i = start; i <= end; i++) pages.push(i);
    return pages;
  }

  deleteProduct(id: string, event: Event) {
    event.stopPropagation();
    event.preventDefault();
    if (!confirm('Delete this product and all its variants?')) return;
    this.deleting = true;
    this.productService.delete(id).pipe(takeUntil(this.destroy$)).subscribe({
      next: () => { this.deleting = false; this.loadProducts(); },
      error: () => { this.deleting = false; },
    });
  }

  getVariantCount(product: Product): number {
    return product.variants?.length ?? 0;
  }

  getAttributeKeys(attrs: Record<string, any>): string[] {
    return Object.keys(attrs).slice(0, 4);
  }

  getMinVariantPrice(product: Product): string {
    if (!product.variants?.length) return product.basePrice.toFixed(2);
    const prices = product.variants.filter((v: ProductVariant) => v.price != null).map((v: ProductVariant) => v.price!);
    if (!prices.length) return product.basePrice.toFixed(2);
    return Math.min(...prices).toFixed(2);
  }

  private loadProducts() {
    this.loading = true;
    const filters: ProductFilters = {
      search: this.searchQuery || undefined,
      minPrice: this.minPrice,
      maxPrice: this.maxPrice,
      sort: this.sortBy,
      direction: this.sortDir,
      page: this.currentPage,
      size: this.pageSize,
    };
    this.productService.getAll(filters).pipe(takeUntil(this.destroy$)).subscribe({
      next: (page: Page<Product>) => {
        this.products = page.content;
        this.totalElements = page.totalElements;
        this.totalPages = page.totalPages;
        this.currentPage = page.number;
        this.loading = false;
      },
      error: () => { this.loading = false; },
    });
  }
}
