import { Routes } from '@angular/router';
import { HomeComponent } from './home/home.component';
import { ErrorComponent } from './error/error.component';
import { ProductListComponent } from './product/product-list/product-list.component';
import { ProductDetailComponent } from './product/product-detail/product-detail.component';


export const routes: Routes = [
  {
    path: '',
    component: ProductListComponent,
    title: 'CatalogLab - Products'
  },
  {
    path: 'products',
    component: ProductListComponent,
    title: 'CatalogLab - Products'
  },
  {
    path: 'products/:id',
    component: ProductDetailComponent,
    title: 'CatalogLab - Product'
  },
  {
    path: 'home',
    component: HomeComponent,
    title: 'Welcome to CatalogLab!'
  },
  {
    path: 'error',
    component: ErrorComponent,
    title: 'Error'
  },
  {
    path: '**',
    component: ErrorComponent,
    title: 'Page not found'
  }
];
