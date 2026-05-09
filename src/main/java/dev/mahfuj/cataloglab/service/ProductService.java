package dev.mahfuj.cataloglab.service;

import dev.mahfuj.cataloglab.domain.Product;
import dev.mahfuj.cataloglab.domain.ProductVariants;
import dev.mahfuj.cataloglab.model.ProductDTO;
import dev.mahfuj.cataloglab.model.ProductVariantDTO;
import dev.mahfuj.cataloglab.repos.ProductRepository;
import dev.mahfuj.cataloglab.repos.ProductVariantsRepository;
import dev.mahfuj.cataloglab.util.NotFoundException;
import java.math.BigDecimal;
import java.util.Collections;
import java.util.List;
import java.util.UUID;
import org.springframework.data.domain.Page;
import org.springframework.data.domain.PageRequest;
import org.springframework.data.domain.Pageable;
import org.springframework.data.domain.Sort;
import org.springframework.stereotype.Service;


@Service
public class ProductService {

    private final ProductRepository productRepository;
    private final ProductVariantsRepository productVariantsRepository;

    public ProductService(final ProductRepository productRepository,
                          final ProductVariantsRepository productVariantsRepository) {
        this.productRepository = productRepository;
        this.productVariantsRepository = productVariantsRepository;
    }

    public Page<ProductDTO> findAll(final Pageable pageable) {
        final Page<Product> products = productRepository.findAll(pageable);
        return products.map(product -> mapToDTO(product, Collections.emptyList()));
    }

    public Page<ProductDTO> findFiltered(final String name, final BigDecimal minPrice,
                                         final BigDecimal maxPrice, final Pageable pageable) {
        final Page<Product> products = productRepository.findFiltered(name, minPrice, maxPrice, pageable);
        return products.map(product -> mapToDTO(product, Collections.emptyList()));
    }

    public ProductDTO get(final UUID id) {
        final Product product = productRepository.findById(id)
                .orElseThrow(NotFoundException::new);
        final List<ProductVariants> variants = productVariantsRepository.findAllByProduct_Id(id);
        return mapToDTO(product, variants);
    }

    public UUID create(final ProductDTO productDTO) {
        final Product product = new Product();
        mapToEntity(productDTO, product);
        return productRepository.save(product).getId();
    }

    public void update(final UUID id, final ProductDTO productDTO) {
        final Product product = productRepository.findById(id)
                .orElseThrow(NotFoundException::new);
        mapToEntity(productDTO, product);
        productRepository.save(product);
    }

    public void delete(final UUID id) {
        productRepository.deleteById(id);
    }

    private ProductDTO mapToDTO(final Product product, final List<ProductVariants> variants) {
        final ProductDTO dto = new ProductDTO();
        dto.setId(product.getId());
        dto.setName(product.getName());
        dto.setDescription(product.getDescription());
        dto.setBasePrice(product.getBasePrice());
        dto.setAttributes(product.getAttributes());
        dto.setCreatedAt(product.getCreatedAt());
        dto.setUpdatedAt(product.getUpdatedAt());
        dto.setVariants(variants.stream().map(this::mapVariantToDTO).toList());
        return dto;
    }

    private ProductVariantDTO mapVariantToDTO(final ProductVariants variant) {
        final ProductVariantDTO dto = new ProductVariantDTO();
        dto.setId(variant.getId());
        dto.setSku(variant.getSku());
        dto.setOptions(variant.getOptions());
        dto.setPrice(variant.getPrice());
        dto.setStockQty(variant.getStockQty());
        dto.setIsActive(variant.getIsActive());
        dto.setProductId(variant.getProduct().getId());
        return dto;
    }

    private Product mapToEntity(final ProductDTO productDTO, final Product product) {
        product.setName(productDTO.getName());
        product.setDescription(productDTO.getDescription());
        product.setBasePrice(productDTO.getBasePrice());
        product.setAttributes(productDTO.getAttributes());
        return product;
    }

}
