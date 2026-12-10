from pptx import Presentation

from ._ofis import CORE, core, app_xml
from ._polya import polya, INT, TEXT


@polya(**CORE, creator=TEXT, slides=INT, words=INT, images_count=INT)
def get_pptx(path):
    prs = Presentation(str(path))
    res = core(prs.core_properties)
    res["creator"] = app_xml(path).get("application")
    words = images = 0
    for slide in prs.slides:
        for shape in slide.shapes:
            if shape.has_text_frame:
                words += len(shape.text_frame.text.split())
            images += shape.shape_type == 13  # PICTURE
    res.update(slides=len(prs.slides), words=words, images_count=images)
    return res
