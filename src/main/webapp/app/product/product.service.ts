import { Injectable } from '@angular/core';
import { HttpClient, HttpParams } from '@angular/common/http';
import { Observable } from 'rxjs';
import { environment } from 'environments/environment';

export interface ProductVariant {
  id?: string;
  sku: string;
  options: Record<string, any>;
  price: number | null;
  stockQty: number | null;
  isActive: boolean | null;
  productId?: string;
}

export interface Product {
  id?: string;
  name: string;
  description: string | null;
  basePrice: number;
  attributes: Record<string, any> | null;
  createdAt?: string;
  updatedAt?: string;
  variants?: ProductVariant[];
}

export interface Page<T> {
  content: T[];
  totalElements: number;
  totalPages: number;
  number: number;
  size: number;
  first: boolean;
  last: boolean;
}

export interface ProductFilters {
  search?: string;
  minPrice?: number | null;
  maxPrice?: number | null;
  sort?: string;
  direction?: string;
  page?: number;
  size?: number;
}

@Injectable({ providedIn: 'root' })
export class ProductService {
  private api = `${environment.apiPath}/api/products`;

  constructor(private http: HttpClient) {}

  getAll(filters: ProductFilters = {}): Observable<Page<Product>> {
    let params = new HttpParams();
    if (filters.search) params = params.set('search', filters.search);
    if (filters.minPrice != null) params = params.set('minPrice', filters.minPrice.toString());
    if (filters.maxPrice != null) params = params.set('maxPrice', filters.maxPrice.toString());
    if (filters.sort) params = params.set('sort', filters.sort);
    if (filters.direction) params = params.set('direction', filters.direction);
    params = params.set('page', (filters.page ?? 0).toString());
    params = params.set('size', (filters.size ?? 20).toString());
    return this.http.get<Page<Product>>(this.api, { params });
  }

  get(id: string): Observable<Product> {
    return this.http.get<Product>(`${this.api}/${id}`);
  }

  create(product: Product): Observable<string> {
    return this.http.post<string>(this.api, product);
  }

  update(id: string, product: Product): Observable<string> {
    return this.http.put<string>(`${this.api}/${id}`, product);
  }

  delete(id: string): Observable<void> {
    return this.http.delete<void>(`${this.api}/${id}`);
  }

  getVariants(productId: string): Observable<ProductVariant[]> {
    return this.http.get<ProductVariant[]>(`${this.api}/${productId}/variants`);
  }

  createVariant(productId: string, variant: ProductVariant): Observable<string> {
    return this.http.post<string>(`${this.api}/${productId}/variants`, variant);
  }

  updateVariant(productId: string, variantId: string, variant: ProductVariant): Observable<string> {
    return this.http.put<string>(`${this.api}/${productId}/variants/${variantId}`, variant);
  }

  deleteVariant(productId: string, variantId: string): Observable<void> {
    return this.http.delete<void>(`${this.api}/${productId}/variants/${variantId}`);
  }
}
