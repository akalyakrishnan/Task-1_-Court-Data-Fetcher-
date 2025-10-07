from captcha.image import ImageCaptcha
import random, string, io

def generate_captcha():
    # Generate a random 6-character alphanumeric string
    captcha_text = ''.join(random.choices(string.ascii_uppercase + string.digits, k=6))

    # Create CAPTCHA image
    image = ImageCaptcha(width=280, height=90)
    data = image.generate(captcha_text)

    # Optional: log for debugging
    print(f"[CAPTCHA] Generated: {captcha_text}")

    # Return image buffer and text
    return io.BytesIO(data.read()), captcha_text
