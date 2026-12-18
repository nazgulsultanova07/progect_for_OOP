from io import BytesIO
import numpy as np
from PIL import Image, UnidentifiedImageError
from sklearn.cluster import KMeans
from .color_service import rgb_to_hex

class ImageProcessingError(ValueError):
    """Изображение невозможно обработать."""

class KMeansExtractor:
    """Извлекает основные цвета изображения с помощью K-means."""

    def extract(
        self,
        image_bytes: bytes,
        count: int = 5,
    ) -> list[str]:
        if not 2 <= count <= 10:
            raise ValueError(
                "Количество цветов должно быть от 2 до 10"
            )
        try:
            image = Image.open(BytesIO(image_bytes)).convert("RGB")
            image.thumbnail((180, 180))
            pixels = np.asarray(image).reshape(-1, 3)
            if len(pixels) < count:
                raise ImageProcessingError(
                    "В изображении недостаточно пикселей"
                )
            model = KMeans(
                n_clusters=count,
                random_state=42,
                n_init=10,
            )
            model.fit(pixels)
            centers = model.cluster_centers_
            labels, frequencies = np.unique(
                model.labels_,
                return_counts=True,
            )
            ordered = sorted(
                zip(labels, frequencies),
                key=lambda item: item[1],
                reverse=True,
            )
            return [
                rgb_to_hex(centers[label])
                for label, _ in ordered
            ]
        except (UnidentifiedImageError, OSError) as exc:
            raise ImageProcessingError(
                "Файл не является корректным изображением"
            ) from exc