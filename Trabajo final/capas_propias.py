"""
capas_propias.py
Capas personalizadas del proyecto. Deben importarse antes de cargar un modelo que las use
(keras.models.load_model), por ejemplo en 06_Evaluacion_Externa.ipynb.
"""
import keras


@keras.saving.register_keras_serializable(package='aguacate')
class PreprocesoVGG16(keras.layers.Layer):
    """Equivale a keras.applications.vgg16.preprocess_input dentro del modelo:
    convierte RGB a BGR y resta la media de ImageNet por canal. Espera pixeles de 0 a 255."""

    def call(self, x):
        x = keras.ops.cast(x, 'float32')
        x = keras.ops.flip(x, axis=-1)                       # RGB -> BGR
        media = keras.ops.convert_to_tensor([103.939, 116.779, 123.68], dtype='float32')
        return x - media
