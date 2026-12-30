"""Puts habits.json, the sample and two fonts into page.src.html and writes index.html, one file that works offline."""
import base64, json, os
here = os.path.dirname(os.path.abspath(__file__))
read = lambda name: open(os.path.join(here, name), encoding="utf-8").read()
pack = lambda name: json.dumps(json.loads(read(name))).replace("</", "<\\/")


def font(family, name, weights):
    with open(os.path.join(here, "fonts", name), "rb") as file:
        data = base64.b64encode(file.read()).decode()
    return f'@font-face{{font-family:"{family}";font-weight:{weights};src:url(data:font/woff2;base64,{data}) format("woff2")}}'


fonts = font("Say", "SofiaSansExtraCondensed.woff2", "500 900") + "\n" + font("Text", "Fixel.woff2", "400 700")
page = read("page.src.html").replace("/*FONTS*/", fonts).replace("/*HABITS*/", pack("habits.json")).replace("/*SAMPLE*/", pack("sample/conversations.json")).replace("<!--EXPORT-->", read("docs/export.html"))
with open(os.path.join(here, "index.html"), "w", encoding="utf-8") as file:
    file.write(page)
