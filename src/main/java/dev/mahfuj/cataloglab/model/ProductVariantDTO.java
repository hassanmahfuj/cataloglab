package dev.mahfuj.cataloglab.model;

import jakarta.validation.constraints.Digits;
import jakarta.validation.constraints.NotNull;
import jakarta.validation.constraints.Size;
import java.math.BigDecimal;
import java.util.Map;
import java.util.UUID;
import lombok.Getter;
import lombok.Setter;


@Getter
@Setter
public class ProductVariantDTO {

    private UUID id;

    @NotNull
    @Size(max = 255)
    private String sku;

    @NotNull
    private Map<String, Object> options;

    @Digits(integer = 10, fraction = 2)
    private BigDecimal price;

    private Integer stockQty;

    private Boolean isActive;

    private UUID productId;

}
