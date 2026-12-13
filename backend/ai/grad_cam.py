"""Generate Grad-CAM overlays for a trained skin CNN."""
import numpy as np
import tensorflow as tf


def grad_cam(model, image_array, class_index, last_conv_layer="conv2d_1"):
    image = tf.convert_to_tensor(image_array[np.newaxis, ...], dtype=tf.float32)
    grad_model = tf.keras.Model(model.inputs,
                                [model.get_layer(last_conv_layer).output, model.output])
    with tf.GradientTape() as tape:
        conv_output, predictions = grad_model(image)
        loss = predictions[:, class_index]
    gradients = tape.gradient(loss, conv_output)
    weights = tf.reduce_mean(gradients, axis=(0, 1, 2))
    heatmap = tf.reduce_sum(conv_output[0] * weights, axis=-1)
    heatmap = tf.maximum(heatmap, 0) / (tf.reduce_max(heatmap) + 1e-8)
    return heatmap.numpy()
