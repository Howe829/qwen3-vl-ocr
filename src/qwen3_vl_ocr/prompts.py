PROMPTS = {
    "markdown": """
    Spotting all the text in the image
    - Regular text → returned in Markdown format
    - Tables → returned in HTML <table> format
    you don't have to wrap the text with code block
    """,
    "layout_2d": """
    Spotting all the text in the image with word-level, and output in JSON format as [{'bbox_2d': [x1, y1, x2, y2], 'text_content': 'text'}, ...].
    """,
    "structured": """
    Spotting all the fields in the image with word-level, and output in JSON format
    Field instructions:
    """,
}
