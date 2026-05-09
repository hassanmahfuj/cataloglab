package dev.mahfuj.cataloglab.rest;

import dev.mahfuj.cataloglab.model.ProductVariantDTO;
import dev.mahfuj.cataloglab.service.ProductVariantService;
import jakarta.validation.Valid;
import java.util.List;
import java.util.UUID;
import org.springframework.http.HttpStatus;
import org.springframework.http.MediaType;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.DeleteMapping;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.PutMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;


@RestController
@RequestMapping(value = "/api/products/{productId}/variants", produces = MediaType.APPLICATION_JSON_VALUE)
public class ProductVariantResource {

    private final ProductVariantService productVariantService;

    public ProductVariantResource(final ProductVariantService productVariantService) {
        this.productVariantService = productVariantService;
    }

    @GetMapping
    public ResponseEntity<List<ProductVariantDTO>> getAllVariants(
            @PathVariable final UUID productId) {
        return ResponseEntity.ok(productVariantService.findAllByProduct(productId));
    }

    @GetMapping("/{variantId}")
    public ResponseEntity<ProductVariantDTO> getVariant(
            @PathVariable final UUID productId,
            @PathVariable final UUID variantId) {
        return ResponseEntity.ok(productVariantService.get(variantId));
    }

    @PostMapping
    public ResponseEntity<UUID> createVariant(
            @PathVariable final UUID productId,
            @RequestBody @Valid final ProductVariantDTO dto) {
        final UUID createdId = productVariantService.create(productId, dto);
        return new ResponseEntity<>(createdId, HttpStatus.CREATED);
    }

    @PutMapping("/{variantId}")
    public ResponseEntity<UUID> updateVariant(
            @PathVariable final UUID productId,
            @PathVariable final UUID variantId,
            @RequestBody @Valid final ProductVariantDTO dto) {
        productVariantService.update(variantId, dto);
        return ResponseEntity.ok(variantId);
    }

    @DeleteMapping("/{variantId}")
    public ResponseEntity<Void> deleteVariant(
            @PathVariable final UUID productId,
            @PathVariable final UUID variantId) {
        productVariantService.delete(variantId);
        return ResponseEntity.noContent().build();
    }

}
