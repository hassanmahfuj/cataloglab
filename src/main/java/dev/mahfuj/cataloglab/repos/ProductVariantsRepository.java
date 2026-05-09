package dev.mahfuj.cataloglab.repos;

import dev.mahfuj.cataloglab.domain.ProductVariants;
import java.util.List;
import java.util.UUID;
import org.springframework.data.jpa.repository.JpaRepository;


public interface ProductVariantsRepository extends JpaRepository<ProductVariants, UUID> {

    ProductVariants findFirstByProduct_Id(UUID productId);

    List<ProductVariants> findAllByProduct_Id(UUID productId);

    List<ProductVariants> findAllByProduct_IdIn(List<UUID> productIds);

    void deleteAllByProduct_Id(UUID productId);

}
