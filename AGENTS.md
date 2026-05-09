# AGENTS.md — Project Context for AI Sessions

## Quick Reference

- **Stack:** Spring Boot 4.0.6 / Java 21 / Hibernate 7.2.12 / PostgreSQL / Angular 21 / Tailwind 4
- **Build:** `./gradlew compileJava` (Java), `./gradlew clean build` (full with Angular)
- **DB:** PostgreSQL in Docker — `cataloglab` DB, `cataloglab` user, `cataloglab123` password, port 5432
- **App runs on:** `localhost:8080` (API), Angular dev server on `localhost:4200` (or served as static from Spring Boot after build)

## Critical: JSONB / Hibernate 7 Issue

Hibernate 7 (used by Spring Boot 4) **does not auto-configure Jackson for JSON columns**. The `hibernate-jackson` module does **not exist** in Maven Central.

**Current solution:** Custom `AttributeConverter` at `src/main/java/dev/mahfuj/cataloglab/config/JsonConverter.java`. All JSONB columns use `@Convert(converter = JsonConverter.class)` instead of `@JdbcTypeCode(SqlTypes.JSON)`.

- Do NOT use `@JdbcTypeCode(SqlTypes.JSON)` — it will fail at runtime
- Do NOT try to add `org.hibernate.orm:hibernate-jackson` — the artifact does not exist in Maven Central
- `com.fasterxml.jackson.core:jackson-databind` is an explicit dependency for the converter

## Project Structure

```
src/main/java/dev/mahfuj/cataloglab/
├── config/JsonConverter.java          # JPA AttributeConverter for Map<String,Object> <-> JSONB
├── domain/
│   ├── Product.java                   # Entity: id(UUID), name, description, price, category, attributes(JSONB), isActive, timestamps
│   └── ProductVariants.java           # Entity: id(UUID), sku, name, price, options(JSONB), isActive, FK->Product, timestamps
├── model/
│   ├── ProductDTO.java                # DTO with variants list, timestamps
│   └── ProductVariantDTO.java         # Variant DTO
├── repos/
│   ├── ProductRepository.java         # findFiltered() JPQL with name search + price range
│   └── ProductVariantsRepository.java # findAllByProduct_Id, findAllByProduct_IdIn
├── service/
│   ├── ProductService.java            # Pagination, search, filter, variant loading
│   └── ProductVariantService.java     # Full variant CRUD
└── rest/
    ├── ProductResource.java           # /api/products (paginated, searchable)
    └── ProductVariantResource.java    # /api/products/{id}/variants

src/main/webapp/app/
├── app.routes.ts                      # /, /products, /products/new, /products/:id
├── common/header/                     # CatalogLab nav bar
└── product/
    ├── product.service.ts             # Angular HTTP service (typed interfaces)
    ├── product-list/                  # Catalog grid + sidebar filters + pagination
    └── product-detail/                # Product edit form + inline variant CRUD table
```

## Database Schema

### products
| Column | Type | Notes |
|--------|------|-------|
| id | UUID | PK, auto-generated |
| name | VARCHAR(255) | NOT NULL |
| description | TEXT | |
| price | DECIMAL(10,2) | NOT NULL |
| category | VARCHAR(100) | NOT NULL |
| attributes | JSONB | Map<String,Object> via JsonConverter |
| is_active | BOOLEAN | Default true |
| created_at | TIMESTAMPTZ | Auto (auditing) |
| updated_at | TIMESTAMPTZ | Auto (auditing) |

### product_variants
| Column | Type | Notes |
|--------|------|-------|
| id | UUID | PK, auto-generated |
| product_id | UUID | FK -> products, ON DELETE CASCADE |
| sku | VARCHAR(100) | UNIQUE, NOT NULL |
| name | VARCHAR(255) | NOT NULL |
| price | DECIMAL(10,2) | NOT NULL |
| options | JSONB | NOT NULL, Map<String,Object> via JsonConverter |
| is_active | BOOLEAN | Default true |
| created_at | TIMESTAMPTZ | Auto (auditing) |
| updated_at | TIMESTAMPTZ | Auto (auditing) |

## Seed Data

```bash
python3 generate_million_products.py --count 1000000 --output ./seed_data
# Then import via Docker (see README.md for full command)
```

## Design System

- **Primary color:** `#7C3AED` (purple-600)
- **Fonts:** Nunito Sans (body), Rubik (headings)
- **UI:** Accessible, clean, card-based product grid, sidebar filters

## What NOT To Do

- Do NOT use `@JdbcTypeCode(SqlTypes.JSON)` — runtime error on Hibernate 7
- Do NOT try `org.hibernate.orm:hibernate-jackson` dependency — does not exist in Maven Central
- Do NOT add Spring Security — not required for this project
- Do NOT modify `application.yml` DB settings without updating Docker config
