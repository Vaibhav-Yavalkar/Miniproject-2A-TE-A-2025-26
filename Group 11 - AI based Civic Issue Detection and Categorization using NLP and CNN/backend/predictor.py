import joblib
import tensorflow as tf
import numpy as np
from PIL import Image 

# ------------ Load Models ------------
nlp_model_data = joblib.load("nlp_model.pkl")
nlp_model = nlp_model_data["model"]
vectorizer = nlp_model_data["vectorizer"]
label_encoder = nlp_model_data["label_encoder"]

cnn_model = tf.keras.models.load_model("cnn_model.keras")

CATEGORIES = ["Infrastructure & Utilities", "Public Health & Hygiene", "Sanitation & Waste Management"]


# ------------ Preprocessing ------------
def preprocess_image(image_path):
    img = Image.open(image_path).convert("RGB")
    img = img.resize((256, 256))
    img_array = np.array(img) / 255.0
    return np.expand_dims(img_array, axis=0)


# ------------ Prediction Function ------------
def predict_category(text, image_path):

    # IF no image uploaded (placeholder)
    if "placeholder.jpg" in image_path.lower():
        X_new = vectorizer.transform([text])
        pred_encoded = nlp_model.predict(X_new)
        pred_category = label_encoder.inverse_transform(pred_encoded)[0]
        return {"category": pred_category, "source": "NLP only"}

    # Image uploaded → CNN + NLP integration
    else:
        # CNN Prediction
        img_array = preprocess_image(image_path)
        cnn_pred = cnn_model.predict(img_array)[0]
        cnn_conf = np.max(cnn_pred)
        cnn_label = CATEGORIES[np.argmax(cnn_pred)]

        # NLP Prediction
        X_new = vectorizer.transform([text])
        pred_encoded = nlp_model.predict(X_new)
        pred_category = label_encoder.inverse_transform(pred_encoded)[0]
        nlp_pred = nlp_model.predict_proba(X_new)[0]

        # CNN confidence threshold logic
        if cnn_conf > 0.5:
            final_cat = cnn_label
            source = "CNN dominant"
        else:
            # Weighted hybrid
            combined = 0.5 * cnn_pred + 0.5 * nlp_pred
            final_cat = CATEGORIES[np.argmax(combined)]
            source = "Hybrid decision"

        return {"category": final_cat, "source": source}
