# CatalogLab

This app was created with Bootify.io - tips on working with the code [can be found here](https://bootify.io/next-steps/).

## Development

Update your local database connection in `application.yml` or create your own `application-local.yml` file to override settings for development.

During development it is recommended to use the profile `local`. In IntelliJ `-Dspring.profiles.active=local` can be added in the VM options of the Run Configuration after enabling this property in "Modify options".

Lombok must be supported by your IDE. For IntelliJ install the Lombok plugin and enable annotation processing - [learn more](https://bootify.io/next-steps/spring-boot-with-lombok.html).

In addition to the Spring Boot application, the development server must also be started - for this [Node.js](https://nodejs.org/) version 24 is required. Angular CLI and required dependencies must be installed once:

```
npm install -g @angular/cli
npm install
```

The development server can be started as follows:

```
ng serve
```

Your application is now accessible under `localhost:4200`.

Add code using Angular schematics with `ng generate ...`.
Frontend unit tests can be executed with `ng test`.
Generate a messages.json for translation with `ng extract-i18n --format=json`.

## Build

The application can be built using the following command:

```
gradlew clean build
```

Start your application with the following command - here with the profile `production`:

```
java -Dspring.profiles.active=production -jar ./build/libs/ecommerce-0.0.1-SNAPSHOT.jar
```

If required, a Docker image can be created with the Spring Boot plugin. Add `SPRING_PROFILES_ACTIVE=production` as environment variable when running the container.

```
gradlew bootBuildImage --imageName=dev.mahfuj/ecommerce
```

## Seed Data

A Python script is provided to generate large volumes of random product data for development and testing.

### Prerequisites

- Python 3.6+
- PostgreSQL running in Docker

### Generate SQL files

```bash
python3 generate_million_products.py --count 1000000 --output ./seed_data
```

Options:
- `--count` — number of products to generate (default: 1,000,000)
- `--output` — output directory for SQL files (default: `./seed_data`)
- `--batch-size` — rows per INSERT statement (default: 10,000)

This produces two files in `./seed_data/`:
- `01_products.sql` — product rows
- `02_product_variants.sql` — product variant rows

### Insert into database (Docker)

First, find your PostgreSQL container name:

```bash
docker ps
```

Then import with `synchronous_commit` disabled for faster bulk inserts:

```bash
(echo "SET synchronous_commit = off;"; cat ./seed_data/01_products.sql) | docker exec -i <container_name> psql -U <db_user> -d <db_name> -f /dev/stdin
(echo "SET synchronous_commit = off;"; cat ./seed_data/02_product_variants.sql) | docker exec -i <container_name> psql -U <db_user> -d <db_name> -f /dev/stdin
```

Replace `<container_name>`, `<db_user>`, and `<db_name>` with your actual values.

### Product categories generated

The script generates products across 9 categories with realistic attributes and variant combinations:

| Category    | Variant dimensions         |
|-------------|---------------------------|
| T-Shirts    | size × color              |
| Laptops     | RAM × storage             |
| Shoes       | size × color              |
| Phones      | storage × color           |
| Headphones  | color                     |
| Books       | format                    |
| Furniture   | color                     |
| Suitcases   | size × color              |
| Fitness     | weight × color            |

## Important Technical Notes

### Hibernate 7 + JSONB Mapping (Spring Boot 4)

This project uses **Spring Boot 4.0.6** with **Hibernate 7.2.12.Final**. Hibernate 7 removed automatic Jackson-based JSON mapping. The `org.hibernate.orm:hibernate-jackson` module does **not** exist in Maven Central for this version.

**Solution applied:** Instead of `@JdbcTypeCode(SqlTypes.JSON)`, all JSONB columns use `@Convert(converter = JsonConverter.class)` with a custom JPA `AttributeConverter` (`dev.mahfuj.cataloglab.config.JsonConverter`) that serializes/deserializes `Map<String, Object>` via Jackson.

- **Affected entities:** `Product.attributes`, `ProductVariants.options`
- **Converter:** `src/main/java/dev/mahfuj/cataloglab/config/JsonConverter.java`
- **Do NOT** switch back to `@JdbcTypeCode(SqlTypes.JSON)` unless a proper Hibernate 7 JSON FormatMapper is available.

### Tech Stack Summary

| Layer | Technology |
|-------|-----------|
| Backend | Spring Boot 4.0.6, Java 21, Hibernate 7.2.12, PostgreSQL (Docker) |
| Frontend | Angular 21, Tailwind CSS 4, Standalone components |
| Build | Gradle (with node-gradle plugin for Angular build) |
| Database | PostgreSQL — `cataloglab` DB, `cataloglab` user, password `cataloglab123` |
| JSONB | Custom `JsonConverter` (not Hibernate's built-in mapper) |

### Key API Endpoints

- `GET /api/products` — paginated list with `?search=&minPrice=&maxPrice=&page=&size=&sort=` query params
- `GET /api/products/{id}` — single product with variants
- `POST /api/products` — create product
- `PUT /api/products/{id}` — update product
- `DELETE /api/products/{id}` — delete product (cascades to variants via DB)
- `GET /api/products/{id}/variants` — list variants for a product
- `POST /api/products/{id}/variants` — create variant
- `PUT /api/products/{productId}/variants/{id}` — update variant
- `DELETE /api/products/{productId}/variants/{id}` — delete variant

### Angular Routes

| Route | Component |
|-------|-----------|
| `/` | `ProductListComponent` (redirects to `/products`) |
| `/products` | `ProductListComponent` — catalog grid with sidebar filters |
| `/products/new` | `ProductDetailComponent` — create product |
| `/products/:id` | `ProductDetailComponent` — edit product + variant CRUD |

### Build Commands

```bash
./gradlew compileJava          # Compile Java only
./gradlew clean build          # Full build (includes Angular via node-gradle)
./gradlew bootRun              # Run Spring Boot (profile: local by default)
```

## Further readings

* [Gradle user manual](https://docs.gradle.org/)  
* [Spring Boot reference](https://docs.spring.io/spring-boot/docs/current/reference/htmlsingle/)  
* [Spring Data JPA reference](https://docs.spring.io/spring-data/jpa/reference/jpa.html)
* [Learn Angular](https://angular.dev/tutorials/learn-angular)  
* [Angular CLI](https://angular.dev/tools/cli)
* [Tailwind CSS](https://tailwindcss.com/)  
