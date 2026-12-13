"""Train a documented CNN checkpoint for supported skin conditions.

Usage:
  python ai/train_skin_model.py --data-dir /path/to/dataset --epochs 25

The dataset must contain one subdirectory per condition, and must be split into
train/validation/test directories. This script does not invent labels or metrics.
"""
import argparse
from pathlib import Path
import tensorflow as tf


def build_model(input_shape, class_count):
    model = tf.keras.Sequential([
        tf.keras.layers.Rescaling(1 / 255, input_shape=input_shape),
        tf.keras.layers.Conv2D(32, 3, activation="relu"),
        tf.keras.layers.MaxPooling2D(),
        tf.keras.layers.Conv2D(64, 3, activation="relu"),
        tf.keras.layers.MaxPooling2D(),
        tf.keras.layers.Flatten(),
        tf.keras.layers.Dense(128, activation="relu"),
        tf.keras.layers.Dropout(0.3),
        tf.keras.layers.Dense(class_count, activation="softmax"),
    ])
    model.compile(optimizer="adam", loss="sparse_categorical_crossentropy",
                  metrics=["accuracy"])
    return model


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--data-dir", type=Path, required=True)
    parser.add_argument("--epochs", type=int, default=25)
    parser.add_argument("--output", type=Path, default=Path("models/skin_cnn.keras"))
    args = parser.parse_args()
    train = tf.keras.utils.image_dataset_from_directory(args.data_dir / "train", image_size=(224, 224))
    validation = tf.keras.utils.image_dataset_from_directory(args.data_dir / "validation", image_size=(224, 224))
    test = tf.keras.utils.image_dataset_from_directory(args.data_dir / "test", image_size=(224, 224))
    class_count = len(train.class_names)
    model = build_model((224, 224, 3), class_count)
    model.fit(train, validation_data=validation, epochs=args.epochs)
    loss, accuracy = model.evaluate(test)
    print(f"Test loss: {loss:.4f}; test accuracy: {accuracy:.4f}")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    model.save(args.output)
    (args.output.parent / "class_names.txt").write_text("\n".join(train.class_names))


if __name__ == "__main__":
    main()
