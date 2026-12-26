# Araby Pixel

A pixel typeface for Arabic and Latin, drawn on one grid. Free for any use under the SIL Open Font License.

![Araby Pixel in Arabic and Latin](docs/specimen.png)

Pixel fonts for Arabic usually stop at the letters: no joined forms, no vowel marks, or a Latin that belongs to another font. Araby Pixel is drawn as one. The Arabic joins in all four forms, lam-alef is a letter of its own, and vowel marks sit where they belong. It is made for game menus, chat screens, small displays and retro headlines.

**[Try it in your browser](https://arabybot.com/tools/arabic-pixel-font?lang=en)** or download the [latest release](https://github.com/arabybot/araby-pixel/releases/latest).

## Inside

- Arabic letters with their joined forms, lam-alef, tatweel, and the extra letters پ چ ژ ڤ گ
- Vowel marks, shadda and superscript alef, placed by the font
- Western and Eastern Arabic digits, Arabic comma, semicolon and question mark
- Latin for Western Europe (Latin-1 and Windows 1252)
- Arrows, check marks, a heart, a star, a chat bubble and a small robot

## Using it

Set it at **12 pixels or a multiple of 12** (24, 36, 48). At those sizes one square of the drawing is a whole number of screen pixels and the edges are sharp.

On a web page:

```css
@font-face {
  font-family: "Araby Pixel";
  src: url("ArabyPixel-Regular.woff2") format("woff2");
  font-display: swap;
}
h1 { font-family: "Araby Pixel", sans-serif; letter-spacing: 0; }
```

Keep `letter-spacing` at 0 for Arabic: any other value pulls the joined letters apart.

## Building

The letters are plain text files in `src/`, so a change to a letter is a change to a line of text.

```bash
pip install fonttools brotli uharfbuzz
python3 src/build.py            # writes fonts/ArabyPixel-Regular.ttf and .woff2
python3 tests/check.py fonts/ArabyPixel-Regular.ttf
```

## Licence

SIL Open Font License 1.1, see [OFL.txt](OFL.txt). You may use it in anything, sell what you make with it, and change it.

Made by [ArabyBot](https://arabybot.com), a messaging platform for Arabic-speaking businesses. A letter is missing or looks wrong? Open an issue or write to support@arabybot.com.
