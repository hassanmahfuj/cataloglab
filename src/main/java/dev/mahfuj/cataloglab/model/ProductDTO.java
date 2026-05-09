package dev.mahfuj.cataloglab.model;

import java.math.BigDecimal;
import java.time.OffsetDateTime;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import lombok.Getter;
import lombok.Setter;


@Getter
@Setter
public class ProductDTO {

    private UUID id;
    private String name;
    private String description;
    private BigDecimal basePrice;
    private Map<String, Object> attributes;
    private OffsetDateTime createdAt;
    private OffsetDateTime updatedAt;
    private List<ProductVariantDTO> variants;

}
