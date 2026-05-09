package dev.mahfuj.cataloglab.service;

import dev.mahfuj.cataloglab.domain.Product;
import dev.mahfuj.cataloglab.domain.ProductVariants;
import dev.mahfuj.cataloglab.model.ProductVariantDTO;
import dev.mahfuj.cataloglab.repos.ProductRepository;
import dev.mahfuj.cataloglab.repos.ProductVariantsRepository;
import dev.mahfuj.cataloglab.util.NotFoundException;
import java.util.List;
import java.util.UUID;
import org.springframework.stereotype.Service;


@Service
public class ProductVariantService {

    private final ProductVariantsRepository productVariantsRepository;
    private final ProductRepository productRepository;

    public ProductVariantService(final ProductVariantsRepository productVariantsRepository,
                                 final ProductRepository productRepository) {
        this.productVariantsRepository = productVariantsRepository;
        this.productRepository = productRepository;
    }

    public List<ProductVariantDTO> findAllByProduct(final UUID productId) {
        return productVariantsRepository.findAllByProduct_Id(productId).stream()
                .map(this::mapToDTO)
                .toList();
    }

    public ProductVariantDTO get(final UUID id) {
        return productVariantsRepository.findById(id)
                .map(this::mapToDTO)
                .orElseThrow(NotFoundException::new);
    }

    public UUID create(final UUID productId, final ProductVariantDTO dto) {
        final Product product = productRepository.findById(productId)
                .orElseThrow(NotFoundException::new);
        final ProductVariants variant = new ProductVariants();
        mapToEntity(dto, variant, product);
        return productVariantsRepository.save(variant).getId();
    }

    public void update(final UUID id, final ProductVariantDTO dto) {
        final ProductVariants variant = productVariantsRepository.findById(id)
                .orElseThrow(NotFoundException::new);
        mapToEntity(dto, variant, variant.getProduct());
        productVariantsRepository.save(variant);
    }

    public void delete(final UUID id) {
        productVariantsRepository.deleteById(id);
    }

    private ProductVariantDTO mapToDTO(final ProductVariants variant) {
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

    private void mapToEntity(final ProductVariantDTO dto, final ProductVariants variant, final Product product) {
        variant.setProduct(product);
        variant.setSku(dto.getSku());
        variant.setOptions(dto.getOptions());
        variant.setPrice(dto.getPrice());
        variant.setStockQty(dto.getStockQty());
        variant.setIsActive(dto.getIsActive());
    }

}
