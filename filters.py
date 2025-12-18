import math

def apply_grayscale(img):
    width, height = img.size
    out = img.copy()
    out_pixels = out.load()
    pixels = img.load()

    for y in range(height):
        for x in range(width):
            r, g, b = pixels[x, y]
            gray = int(0.299*r + 0.587*g + 0.114*b)
            out_pixels[x, y] = (gray, gray, gray)

    return out



def apply_sepia(img):
    width, height = img.size
    out = img.copy()
    out_pixels = out.load()
    pixels = img.load()

    for y in range(height):
        for x in range(width):
            r, g, b = pixels[x, y]

            tr = int(0.393*r + 0.769*g + 0.189*b)
            tg = int(0.349*r + 0.686*g + 0.168*b)
            tb = int(0.272*r + 0.534*g + 0.131*b)

            out_pixels[x, y] = (
                min(255, tr),
                min(255, tg),
                min(255, tb)
            )
    return out



def apply_invert(img):
    width, height = img.size
    out = img.copy()
    out_pixels = out.load()
    pixels = img.load()

    for y in range(height):
        for x in range(width):
            r, g, b = pixels[x, y]
            out_pixels[x, y] = (255 - r, 255 - g, 255 - b)

    return out


def apply_brightness(img, factor=1.0):
    width, height = img.size
    out = img.copy()
    out_pixels = out.load()
    pixels = img.load()

    for y in range(height):
        for x in range(width):
            r, g, b = pixels[x, y]
            out_pixels[x, y] = (
                min(255, int(r * factor)),
                min(255, int(g * factor)),
                min(255, int(b * factor)),
            )

    return out



def apply_blur(img, radius=2):
    if radius <= 0:
        return img.copy()

    width, height = img.size
    pixels = img.load()
    out = img.copy()
    out_pixels = out.load()


    sigma = radius / 2.0


    ksize = radius * 2 + 1

    kernel = [[0.0] * ksize for _ in range(ksize)]
    total = 0.0

    for y in range(ksize):
        for x in range(ksize):
            dx = x - radius
            dy = y - radius
            value = math.exp(-(dx*dx + dy*dy) / (2 * sigma * sigma))
            kernel[y][x] = value
            total += value

    for y in range(ksize):
        for x in range(ksize):      
            kernel[y][x] /= total

    for y in range(height):
        for x in range(width):

            r_acc = 0.0
            g_acc = 0.0
            b_acc = 0.0

            for ky in range(ksize):
                for kx in range(ksize):

                    px = min(max(x + kx - radius, 0), width - 1)
                    py = min(max(y + ky - radius, 0), height - 1)

                    r, g, b = pixels[px, py]
                    k = kernel[ky][kx]

                    r_acc += r * k
                    g_acc += g * k
                    b_acc += b * k

            out_pixels[x, y] = (
                int(r_acc),
                int(g_acc),
                int(b_acc)
            )

    return out
